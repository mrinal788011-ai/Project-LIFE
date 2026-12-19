// Trusted finite launch fixture. No user-supplied command or inherited handles.
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <userenv.h>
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

int wmain(int argc, wchar_t** argv) {
    if (argc == 3 && std::wstring(argv[1]) == L"--probe") return probe_files(argv[2]);
    if (argc != 2) return 4;
    PSID sid = nullptr;
    std::wstring profile = L"ProjectLIFE.FiniteProbe." + std::to_wstring(GetCurrentProcessId())
                           + L"." + std::to_wstring(GetTickCount64());
    if (FAILED(CreateAppContainerProfile(profile.c_str(), L"LIFE probe", L"Finite CI fixture",
                                         nullptr, 0, &sid)))
        return 1;
    SECURITY_CAPABILITIES caps{};
    caps.AppContainerSid = sid;
    SIZE_T bytes = 0;
    InitializeProcThreadAttributeList(nullptr, 1, 0, &bytes);
    std::vector<BYTE> storage(bytes);
    auto attrs = reinterpret_cast<LPPROC_THREAD_ATTRIBUTE_LIST>(storage.data());
    if (!InitializeProcThreadAttributeList(attrs, 1, 0, &bytes)) {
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
    std::wstring command = L"\"" + exe + L"\" --probe \"" + argv[1] + L"\"";
    DWORD result = 1;
    if (length && length < MAX_PATH && ownLength && ownLength < MAX_PATH &&
        localLength && localLength < MAX_PATH && CopyFileW(self, exe.c_str(), TRUE) &&
        UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                  &caps, sizeof(caps), nullptr, nullptr) &&
        CreateProcessW(exe.c_str(), &command[0], nullptr, nullptr, FALSE,
                       EXTENDED_STARTUPINFO_PRESENT | CREATE_SUSPENDED | CREATE_NO_WINDOW,
                       nullptr, system, &startup.StartupInfo, &child)) {
        HANDLE token{};
        DWORD flag = 0, size = 0, code = 0;
        if (OpenProcessToken(child.hProcess, TOKEN_QUERY, &token)) {
            if (GetTokenInformation(token, TokenIsAppContainer, &flag, sizeof(flag), &size)
                && size == sizeof(flag) && flag == 1 && ResumeThread(child.hThread) != DWORD(-1)
                && WaitForSingleObject(child.hProcess, 3000) == WAIT_OBJECT_0
                && GetExitCodeProcess(child.hProcess, &code) && code == 3)
                result = 0;
            if (result) std::fprintf(stderr, "token flag %lu, exit %lu, error %lu\n", flag, code, GetLastError());
            CloseHandle(token);
        }
        if (result) {
            TerminateProcess(child.hProcess, 1);
            WaitForSingleObject(child.hProcess, 3000);
        }
        CloseHandle(child.hThread);
        CloseHandle(child.hProcess);
    }
    if (result) std::fprintf(stderr, "container smoke failed (last error %lu)\n", GetLastError());
    DeleteProcThreadAttributeList(attrs);
    FreeSid(sid);
    DeleteFileW(exe.c_str());
    if (FAILED(DeleteAppContainerProfile(profile.c_str()))) return 3;
    return result;
}
