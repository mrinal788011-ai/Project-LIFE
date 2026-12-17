// Trusted finite launch fixture. No user-supplied command or inherited handles.
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <userenv.h>
#include <cstdio>
#include <vector>
#include <string>

int main() {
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
    std::wstring exe = std::wstring(system) + L"\\cmd.exe";
    wchar_t command[] = L"cmd.exe /d /c exit 55";
    DWORD result = 1;
    if (length && length < MAX_PATH &&
        UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                  &caps, sizeof(caps), nullptr, nullptr) &&
        CreateProcessW(exe.c_str(), command, nullptr, nullptr, FALSE,
                       EXTENDED_STARTUPINFO_PRESENT | CREATE_SUSPENDED | CREATE_NO_WINDOW,
                       nullptr, system, &startup.StartupInfo, &child)) {
        HANDLE token{};
        DWORD flag = 0, size = 0, code = 0;
        if (OpenProcessToken(child.hProcess, TOKEN_QUERY, &token)) {
            if (GetTokenInformation(token, TokenIsAppContainer, &flag, sizeof(flag), &size)
                && size == sizeof(flag) && flag == 1 && ResumeThread(child.hThread) != DWORD(-1)
                && WaitForSingleObject(child.hProcess, 3000) == WAIT_OBJECT_0
                && GetExitCodeProcess(child.hProcess, &code) && code == 55)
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
    if (FAILED(DeleteAppContainerProfile(profile.c_str()))) return 3;
    return result;
}
