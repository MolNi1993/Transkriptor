/*
 * Transkriptor.exe – Starter fuer Transkriptor
 *
 * Laedt das mitgelieferte Python (python\python312.dll) in diesen Prozess und
 * fuehrt "python -X utf8 -m transkriptor [Dateien ...]" aus. Dadurch erscheint
 * das Programm in Taskleiste und Task-Manager als "Transkriptor" mit eigenem
 * Symbol. Kompilieren (MinGW):
 *   x86_64-w64-mingw32-gcc -O2 -municode -mwindows launcher.c launcher.res.o -o Transkriptor.exe
 */
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <shellapi.h>
#include <wchar.h>
#include <stdio.h>

typedef int (__cdecl *PyMainW)(int, wchar_t **);

#define TITLE L"@NAME@"
#define BUF 32768

static wchar_t exe_path[BUF], base_dir[BUF], py_dir[BUF], py_dll[BUF], py_exe[BUF], pyw_exe[BUF];

static int fail(const wchar_t *de, const wchar_t *en)
{
    static wchar_t msg[BUF];
    const wchar_t *text = PRIMARYLANGID(GetUserDefaultUILanguage()) == LANG_GERMAN ? de : en;
    swprintf(msg, BUF, L"%ls\n\n%ls", text, py_dll);
    MessageBoxW(NULL, msg, TITLE, MB_OK | MB_ICONERROR);
    return 1;
}

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE prev, LPWSTR cmd, int show)
{
    (void)inst; (void)prev; (void)cmd; (void)show;

    DWORD n = GetModuleFileNameW(NULL, exe_path, BUF);
    if (n == 0 || n >= BUF)
        return fail(L"Programmpfad konnte nicht ermittelt werden.", L"The program path could not be determined.");
    wcscpy(base_dir, exe_path);
    wchar_t *slash = wcsrchr(base_dir, L'\\');
    if (slash)
        *slash = L'\0';

    swprintf(py_dir, BUF, L"%ls\\python", base_dir);
    swprintf(py_dll, BUF, L"%ls\\python312.dll", py_dir);
    swprintf(py_exe, BUF, L"%ls\\python.exe", py_dir);
    swprintf(pyw_exe, BUF, L"%ls\\pythonw.exe", py_dir);

    /* Fuer das Programm: Installationsordner und Interpreter fuer Arbeitsprozesse */
    SetEnvironmentVariableW(L"TRANSKRIPTOR_HOME", base_dir);
    SetEnvironmentVariableW(L"TRANSKRIPTOR_PYTHON", py_exe);
    SetEnvironmentVariableW(L"TRANSKRIPTOR_PYTHONW", pyw_exe);

    /* Laufzeit-DLLs (MSVC) liegen im python-Ordner */
    AddDllDirectory(py_dir);
    SetDllDirectoryW(py_dir);

    HMODULE py = LoadLibraryExW(py_dll, NULL, LOAD_WITH_ALTERED_SEARCH_PATH);
    if (!py)
        return fail(L"Python konnte nicht geladen werden. Bitte das Programm neu installieren.",
                    L"Python could not be loaded. Please reinstall the program.");
    PyMainW py_main = (PyMainW)(void *)GetProcAddress(py, "Py_Main");
    if (!py_main)
        return fail(L"Py_Main wurde nicht gefunden.", L"Py_Main was not found.");

    int argc = 0;
    wchar_t **argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    int extra = argc > 1 ? argc - 1 : 0;
    int total = 5 + extra;
    wchar_t **args = (wchar_t **)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, sizeof(wchar_t *) * (total + 1));
    if (!args)
        return fail(L"Zu wenig Arbeitsspeicher.", L"Not enough memory.");
    args[0] = exe_path;
    args[1] = L"-X";
    args[2] = L"utf8";
    args[3] = L"-m";
    args[4] = L"transkriptor";
    for (int i = 0; i < extra; i++)
        args[5 + i] = argv[1 + i];
    args[total] = NULL;
    return py_main(total, args);
}
