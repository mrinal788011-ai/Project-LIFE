// Trusted finite launch fixture. No user-supplied command or inherited handles.
#define _WIN32_WINNT 0x0A00
#include <winsock2.h>
#include <windows.h>
#include <iphlpapi.h>
#pragma comment(lib, "iphlpapi.lib")
#pragma comment(lib, "ws2_32.lib")
#include <userenv.h>
#include <sddl.h>
#include <cstdio>
#include <vector>
#include <string>

// Bit 0 means read explicitly denied, bit 1 means create explicitly denied.
static int probe_files(const std::wstring& directory) {
    int mask = 0;
    HANDLE input = CreateFileW((directory + L"\\input").c_str(), GENERIC_READ, FILE_SHARE_READ,
                               nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (input == INVALID_HANDLE_VALUE) {
        if (GetLastError() != ERROR_ACCESS_DENIED) return 10;
        mask |= 1;
    } else {
        char marker = 0;
        DWORD count = 0;
        BOOL ok = ReadFile(input, &marker, 1, &count, nullptr);
        CloseHandle(input);
        if (!ok || count != 1 || marker != 'L') return 11;
    }
    HANDLE output = CreateFileW((directory + L"\\output").c_str(), GENERIC_WRITE, 0,
                                nullptr, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (output == INVALID_HANDLE_VALUE) {
        if (GetLastError() != ERROR_ACCESS_DENIED) return 12;
        mask |= 2;
    } else {
        DWORD count = 0;
        BOOL ok = WriteFile(output, "L", 1, &count, nullptr);
        CloseHandle(output);
        if (!ok || count != 1) return 13;
    }
    return mask;
}

// Carry diagnostic detail in the child exit code without inherited handles.
enum class SocketStage { startup = 1, create, configure, connect, poll, status, send };
static int socket_failure(SocketStage stage, int error) {
    return (static_cast<int>(stage) << 16) | (error & 0xffff);
}

// Only an explicit Winsock permission error counts as denial.
// Test only key-open rights. Never enumerate or return registry contents.
static LSTATUS catalog_query_access() {
    HKEY key{};
    LSTATUS status = RegOpenKeyExW(HKEY_LOCAL_MACHINE,
        L"SYSTEM\\CurrentControlSet\\Services\\WinSock2\\Parameters\\Protocol_Catalog9",
        0, KEY_QUERY_VALUE, &key);
    if (status == ERROR_SUCCESS) RegCloseKey(key);
    return status;
}

static int probe_loopback(unsigned short port) {
    WSADATA data{};
    int startup = WSAStartup(MAKEWORD(2, 2), &data);
    if (startup) {
        LSTATUS status = catalog_query_access();
        // High byte: 1 = opened, 2 = denied, 3 = other failure.
        int catalog = status == ERROR_SUCCESS ? 1 : status == ERROR_ACCESS_DENIED ? 2 : 3;
        return (catalog << 24) | socket_failure(SocketStage::startup, startup);
    }
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_port = htons(port);
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    SOCKET peer = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    int result = 20;
    if (peer == INVALID_SOCKET) {
        int error = WSAGetLastError();
        result = error == WSAEACCES ? 4 : socket_failure(SocketStage::create, error);
    } else {
        u_long nonblocking = 1;
        if (ioctlsocket(peer, FIONBIO, &nonblocking) != 0) {
            result = socket_failure(SocketStage::configure, WSAGetLastError());
        } else {
            int error = connect(peer, reinterpret_cast<sockaddr*>(&address), sizeof(address)) == 0
                        ? 0 : WSAGetLastError();
            if (error == WSAEWOULDBLOCK) {
                fd_set writable, failed;
                FD_ZERO(&writable);
                FD_ZERO(&failed);
                FD_SET(peer, &writable);
                FD_SET(peer, &failed);
                timeval timeout{1, 0};
                int ready = select(0, nullptr, &writable, &failed, &timeout);
                int length = sizeof(error);
                if (ready == 0) error = WSAETIMEDOUT;
                else if (ready < 0) error = socket_failure(SocketStage::poll, WSAGetLastError());
                else if (getsockopt(peer, SOL_SOCKET, SO_ERROR,
                         reinterpret_cast<char*>(&error), &length)) error = socket_failure(SocketStage::status, WSAGetLastError());
            }
            if (error == WSAEACCES) result = 4;
            else if (error == WSAETIMEDOUT) result = 32;
            else if (error) result = error >= 65536 ? error : socket_failure(SocketStage::connect, error);
            else result = send(peer, "L", 1, 0) == 1 ? 0 : socket_failure(SocketStage::send, WSAGetLastError());
        }
        closesocket(peer);
    }
    WSACleanup();
    return result;
}

// Only the trusted launcher reads the table. Keep the observed port local to this test.
static unsigned short observe_source(const PROCESS_INFORMATION& child, unsigned short destination) {
    std::vector<DWORD> buffer(16384);
    for (int attempt = 0; attempt < 20; ++attempt) {
        DWORD bytes = static_cast<DWORD>(buffer.size() * sizeof(DWORD));
        DWORD status = GetExtendedTcpTable(buffer.data(), &bytes, FALSE, AF_INET,
                                           TCP_TABLE_OWNER_PID_CONNECTIONS, 0);
        if (status == ERROR_INSUFFICIENT_BUFFER && bytes <= 1024 * 1024) {
            buffer.resize((bytes + sizeof(DWORD) - 1) / sizeof(DWORD));
        } else if (status == NO_ERROR) {
            auto table = reinterpret_cast<const MIB_TCPTABLE_OWNER_PID*>(buffer.data());
            for (DWORD i = 0; i < table->dwNumEntries; ++i) {
                const auto& row = table->table[i];
                if (row.dwOwningPid == child.dwProcessId &&
                    row.dwLocalAddr == htonl(INADDR_LOOPBACK) &&
                    row.dwRemoteAddr == htonl(INADDR_LOOPBACK) &&
                    ntohs(static_cast<u_short>(row.dwRemotePort)) == destination)
                    return ntohs(static_cast<u_short>(row.dwLocalPort));
            }
        } else break;
        if (WaitForSingleObject(child.hProcess, 20) != WAIT_TIMEOUT) break;
    }
    return 0;
}

// Compare two descriptors on the same suspended token. A successful API call
// and an explicit access decision are both required for each result.
static bool check_package_read(HANDLE token, const wchar_t* sddl, bool expected) {
    PSECURITY_DESCRIPTOR descriptor = nullptr;
    if (!ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, SDDL_REVISION_1,
                                                            &descriptor, nullptr)) return false;
    GENERIC_MAPPING mapping{1, 2, 4, 7};
    PRIVILEGE_SET privileges{};
    DWORD bytes = sizeof(privileges), granted = 0;
    BOOL allowed = FALSE;
    BOOL checked = AccessCheck(descriptor, token, 1, &mapping, &privileges, &bytes,
                               &granted, &allowed);
    LocalFree(descriptor);
    return checked && (expected ? allowed && (granted & 1) : !allowed && granted == 0);
}

int wmain(int argc, wchar_t** argv) {
    if (argc == 4 && std::wstring(argv[1]) == L"--probe") {
        // A restricted probe must never inherit the launcher's environment.
        if (GetEnvironmentVariableW(L"LIFE_RESTRICTED_ENV_CANARY", nullptr, 0)) return 64;
        int files = probe_files(argv[2]);
        int network = probe_loopback(static_cast<unsigned short>(_wtoi(argv[3])));
        return network >= 65536 ? network : files | network;
    }
    if (argc != 3) return 4;
    PSID sid = nullptr;
    std::wstring profile = L"ProjectLIFE.FiniteProbe." + std::to_wstring(GetCurrentProcessId())
                           + L"." + std::to_wstring(GetTickCount64());
    if (FAILED(CreateAppContainerProfile(profile.c_str(), L"LIFE probe", L"Finite CI fixture",
                                         nullptr, 0, &sid)))
        return 1;
    SECURITY_CAPABILITIES caps{};
    caps.AppContainerSid = sid;
    HANDLE job = CreateJobObjectW(nullptr, nullptr);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits{};
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE |
                                              JOB_OBJECT_LIMIT_ACTIVE_PROCESS;
    limits.BasicLimitInformation.ActiveProcessLimit = 1;
    if (!job || !SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits))) {
        if (job) CloseHandle(job);
        DeleteAppContainerProfile(profile.c_str());
        FreeSid(sid);
        return 2;
    }
    DWORD package_policy = PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT;
    SIZE_T bytes = 0;
    InitializeProcThreadAttributeList(nullptr, 3, 0, &bytes);
    std::vector<BYTE> storage(bytes);
    auto attrs = reinterpret_cast<LPPROC_THREAD_ATTRIBUTE_LIST>(storage.data());
    if (!InitializeProcThreadAttributeList(attrs, 3, 0, &bytes)) {
        CloseHandle(job);
        DeleteAppContainerProfile(profile.c_str());
        FreeSid(sid);
        return 2;
    }
    STARTUPINFOEXW startup{};
    startup.StartupInfo.cb = sizeof(startup);
    startup.lpAttributeList = attrs;
    PROCESS_INFORMATION child{};
    wchar_t system[MAX_PATH]{};
    UINT length = GetSystemDirectoryW(system, MAX_PATH);
    wchar_t self[MAX_PATH]{}, local[MAX_PATH]{};
    DWORD ownLength = GetModuleFileNameW(nullptr, self, MAX_PATH);
    DWORD localLength = GetEnvironmentVariableW(L"LOCALAPPDATA", local, MAX_PATH);
    std::wstring exe = std::wstring(local) + L"\\Packages\\" + profile + L"\\probe.exe";
    std::wstring command = L"\"" + exe + L"\" --probe \"" + argv[1] + L"\" " + std::to_wstring(_wtoi(argv[2]));
    wchar_t windows[MAX_PATH]{};
    UINT windows_length = GetSystemWindowsDirectoryW(windows, MAX_PATH);
    std::wstring environment = L"LOCALAPPDATA=";
    if (localLength && localLength < MAX_PATH) environment.append(local, localLength);
    environment.push_back(L'\0');
    environment.append(L"SystemRoot=");
    if (windows_length && windows_length < MAX_PATH) environment.append(windows, windows_length);
    environment.push_back(L'\0'); // c_str() supplies the second terminating NUL.
    DWORD result = 1;
    const char* stage = "validate launcher paths";
    if (windows_length && windows_length < MAX_PATH && length && length < MAX_PATH && ownLength && ownLength < MAX_PATH &&
        localLength && localLength < MAX_PATH && (stage = "copy fixed probe", CopyFileW(self, exe.c_str(), TRUE)) &&
        (stage = "set security capabilities", UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                  &caps, sizeof(caps), nullptr, nullptr)) &&
        (stage = "restrict package access", UpdateProcThreadAttribute(attrs, 0,
                                  PROC_THREAD_ATTRIBUTE_ALL_APPLICATION_PACKAGES_POLICY,
                                  &package_policy, sizeof(package_policy), nullptr, nullptr)) &&
        (stage = "set job list", UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_JOB_LIST,
                                  &job, sizeof(job), nullptr, nullptr)) &&
        (stage = "create suspended probe", CreateProcessW(exe.c_str(), &command[0], nullptr, nullptr, FALSE,
                       EXTENDED_STARTUPINFO_PRESENT | CREATE_SUSPENDED | CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT,
                       &environment[0], system, &startup.StartupInfo, &child))) {
        stage = "verify or execute probe";
        BOOL in_job = FALSE;
        bool owned = IsProcessInJob(child.hProcess, job, &in_job) && in_job;
        if (owned) std::fprintf(stderr, "Suspended probe belongs to bounded job\n");
        unsigned short source = 0;
        HANDLE token{};
        DWORD flag = 0, size = 0, code = 0;
        if (OpenProcessToken(child.hProcess, TOKEN_QUERY | TOKEN_DUPLICATE, &token)) {
            TOKEN_GROUPS capabilities{};
            DWORD capability_bytes = 0;
            bool empty_capabilities = GetTokenInformation(token, TokenCapabilities, &capabilities,
                sizeof(capabilities), &capability_bytes) && capability_bytes >= sizeof(DWORD)
                && capabilities.GroupCount == 0;
            if (empty_capabilities) std::fprintf(stderr, "Suspended probe token: zero capability SIDs\n");
            alignas(TOKEN_APPCONTAINER_INFORMATION) BYTE identity[
                sizeof(TOKEN_APPCONTAINER_INFORMATION) + SECURITY_MAX_SID_SIZE]{};
            DWORD identity_bytes = 0;
            bool expected_profile = GetTokenInformation(token, TokenAppContainerSid, identity,
                sizeof(identity), &identity_bytes) && identity_bytes >= sizeof(TOKEN_APPCONTAINER_INFORMATION);
            if (expected_profile) {
                PSID actual = reinterpret_cast<TOKEN_APPCONTAINER_INFORMATION*>(identity)->TokenAppContainer;
                expected_profile = actual && IsValidSid(actual) && EqualSid(actual, sid);
            }
            if (expected_profile) std::fprintf(stderr, "Suspended probe token: expected profile SID\n");
            DWORD lpac = 0;
            BOOL class_read = GetTokenInformation(token, TokenIsLessPrivilegedAppContainer,
                &lpac, sizeof(lpac), &size);
            bool class_unavailable = !class_read && GetLastError() == ERROR_INVALID_PARAMETER;
            bool restricted_package = false;
            HANDLE impersonation{};
            if (DuplicateToken(token, SecurityImpersonation, &impersonation)) {
                // World permits the user side in both cases. Only the package ACE differs.
                bool ordinary_denied = check_package_read(impersonation,
                    L"O:SYG:SYD:(A;;0x1;;;WD)(A;;0x1;;;S-1-15-2-1)", false);
                bool restricted_allowed = check_package_read(impersonation,
                    L"O:SYG:SYD:(A;;0x1;;;WD)(A;;0x1;;;S-1-15-2-2)", true);
                std::fprintf(stderr, "Package ACL checks: ordinary denied=%d restricted allowed=%d\n",
                             ordinary_denied, restricted_allowed);
                restricted_package = ordinary_denied && restricted_allowed &&
                    (class_unavailable || (class_read && size == sizeof(lpac) && lpac == 1));
                CloseHandle(impersonation);
            }
            if (restricted_package) std::fprintf(stderr, "Suspended probe token: LPAC verified\n");
            if (restricted_package && owned && expected_profile && empty_capabilities && GetTokenInformation(token, TokenIsAppContainer, &flag, sizeof(flag), &size)
                && size == sizeof(flag) && flag == 1 && ResumeThread(child.hThread) != DWORD(-1)
                && ((source = observe_source(child, static_cast<unsigned short>(_wtoi(argv[2])))), true)
                && WaitForSingleObject(child.hProcess, 3000) == WAIT_OBJECT_0
                && GetExitCodeProcess(child.hProcess, &code)) {
                if ((code >> 24) >= 1 && (code >> 24) <= 3 &&
                    ((code >> 16) & 0xff) == static_cast<DWORD>(SocketStage::startup)) {
                    std::fprintf(stderr, "Catalog query control=%ld restricted=%lu\n",
                                 catalog_query_access(), code >> 24);
                    code &= 0x00ffffff;
                }
                if (code >= 65536 && (code >> 16) <= static_cast<DWORD>(SocketStage::send))
                    std::fprintf(stderr, "Socket diagnostic: stage=%lu WSA=%lu\n", code >> 16, code & 0xffff);
                if (code == 7) result = 0;
                else if (code == 35) result = 35;  // File denials plus inconclusive network timeout.
            }
            if (result) std::fprintf(stderr, "token flag %lu, exit %lu, error %lu\n", flag, code, GetLastError());
            CloseHandle(token);
        }
        if (result) {
            TerminateProcess(child.hProcess, 1);
            WaitForSingleObject(child.hProcess, 3000);
        }
        std::printf("%lu %u\n", child.dwProcessId, static_cast<unsigned>(source));
        CloseHandle(child.hThread);
        CloseHandle(child.hProcess);
    }
    if (result) std::fprintf(stderr, "container smoke failed at %s (last error %lu)\n", stage, GetLastError());
    CloseHandle(job);
    DeleteProcThreadAttributeList(attrs);
    FreeSid(sid);
    DeleteFileW(exe.c_str());
    if (FAILED(DeleteAppContainerProfile(profile.c_str()))) return 3;
    return result;
}
