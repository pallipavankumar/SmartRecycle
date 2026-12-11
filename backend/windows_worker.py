"""Local Blender in a zero-capability Windows AppContainer and bounded Job Object."""
import ctypes as C
import os
import csv
import subprocess
import threading
import uuid
from ctypes import wintypes as W

from backend.errors import GenerationError


class SecurityAttributes(C.Structure):
    _fields_ = [('length', W.DWORD), ('descriptor', C.c_void_p), ('inherit', W.BOOL)]


class SecurityCapabilities(C.Structure):
    _fields_ = [('sid', C.c_void_p), ('capabilities', C.c_void_p), ('count', W.DWORD), ('reserved', W.DWORD)]


class StartupInfo(C.Structure):
    _fields_ = [('cb', W.DWORD), ('reserved', W.LPWSTR), ('desktop', W.LPWSTR), ('title', W.LPWSTR),
                ('x', W.DWORD), ('y', W.DWORD), ('xsize', W.DWORD), ('ysize', W.DWORD),
                ('xchars', W.DWORD), ('ychars', W.DWORD), ('fill', W.DWORD), ('flags', W.DWORD),
                ('show', W.WORD), ('reserved2size', W.WORD), ('reserved2', C.c_void_p),
                ('stdin', W.HANDLE), ('stdout', W.HANDLE), ('stderr', W.HANDLE)]


class StartupInfoEx(C.Structure):
    _fields_ = [('info', StartupInfo), ('attributes', C.c_void_p)]


class ProcessInfo(C.Structure):
    _fields_ = [('process', W.HANDLE), ('thread', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]


class BasicLimits(C.Structure):
    _fields_ = [('process_time', C.c_int64), ('job_time', C.c_int64), ('flags', W.DWORD),
                ('min_working', C.c_size_t), ('max_working', C.c_size_t), ('active', W.DWORD),
                ('affinity', C.c_size_t), ('priority', W.DWORD), ('scheduling', W.DWORD)]


class IoCounters(C.Structure):
    _fields_ = [(name, C.c_uint64) for name in ('read_ops', 'write_ops', 'other_ops', 'read_bytes', 'write_bytes', 'other_bytes')]


class ExtendedLimits(C.Structure):
    _fields_ = [('basic', BasicLimits), ('io', IoCounters), ('process_memory', C.c_size_t),
                ('job_memory', C.c_size_t), ('peak_process', C.c_size_t), ('peak_job', C.c_size_t)]


def run_windows_worker(command, runtime, inputs, output, log_path, timeout):
    if os.name != 'nt':
        raise GenerationError('This local worker requires Windows. Use the PC backend with Android Studio.')
    kernel = C.WinDLL('kernel32', use_last_error=True)
    userenv = C.WinDLL('userenv', use_last_error=True)
    advapi = C.WinDLL('advapi32', use_last_error=True)

    def api(library, name, args, result=W.BOOL):
        function = getattr(library, name)
        function.argtypes = args
        function.restype = result
        return function

    pointer = C.c_void_p
    create_profile = api(userenv, 'CreateAppContainerProfile', [W.LPCWSTR, W.LPCWSTR, W.LPCWSTR, pointer, W.DWORD, C.POINTER(pointer)], C.c_long)
    delete_profile = api(userenv, 'DeleteAppContainerProfile', [W.LPCWSTR], C.c_long)
    convert_sid = api(advapi, 'ConvertSidToStringSidW', [pointer, C.POINTER(W.LPWSTR)])
    free_sid = api(advapi, 'FreeSid', [pointer], pointer)
    local_free = api(kernel, 'LocalFree', [pointer], pointer)
    initialize = api(kernel, 'InitializeProcThreadAttributeList', [pointer, W.DWORD, W.DWORD, C.POINTER(C.c_size_t)])
    update = api(kernel, 'UpdateProcThreadAttribute', [pointer, W.DWORD, C.c_size_t, pointer, C.c_size_t, pointer, pointer])
    delete_attributes = api(kernel, 'DeleteProcThreadAttributeList', [pointer], None)
    create_pipe = api(kernel, 'CreatePipe', [C.POINTER(W.HANDLE), C.POINTER(W.HANDLE), C.POINTER(SecurityAttributes), W.DWORD])
    handle_info = api(kernel, 'SetHandleInformation', [W.HANDLE, W.DWORD, W.DWORD])
    create_job = api(kernel, 'CreateJobObjectW', [pointer, W.LPCWSTR], W.HANDLE)
    set_job = api(kernel, 'SetInformationJobObject', [W.HANDLE, C.c_int, pointer, W.DWORD])
    assign_job = api(kernel, 'AssignProcessToJobObject', [W.HANDLE, W.HANDLE])
    create_process = api(kernel, 'CreateProcessW', [W.LPCWSTR, W.LPWSTR, pointer, pointer, W.BOOL,
                        W.DWORD, pointer, W.LPCWSTR, C.POINTER(StartupInfoEx), C.POINTER(ProcessInfo)])
    resume = api(kernel, 'ResumeThread', [W.HANDLE], W.DWORD)
    wait = api(kernel, 'WaitForSingleObject', [W.HANDLE, W.DWORD], W.DWORD)
    exit_code = api(kernel, 'GetExitCodeProcess', [W.HANDLE, C.POINTER(W.DWORD)])
    terminate = api(kernel, 'TerminateProcess', [W.HANDLE, W.UINT])
    close = api(kernel, 'CloseHandle', [W.HANDLE])
    read = api(kernel, 'ReadFile', [W.HANDLE, pointer, W.DWORD, C.POINTER(W.DWORD), pointer])

    def check(value, action):
        if not value:
            raise GenerationError(f'Windows could not {action}: {C.WinError(C.get_last_error())}')
        return value

    profile = 'SmartRecycle.Blender.' + uuid.uuid4().hex
    sid = pointer()
    sid_text_ptr = W.LPWSTR()
    job = None
    attrs = None
    read_handle, write_handle = W.HANDLE(), W.HANDLE()
    process = ProcessInfo()
    reader = None
    sid_text = ''
    acl_paths = []
    completed = False
    try:
        hr = create_profile(profile, 'SmartRecycle Blender worker', 'No network; validated geometry only', None, 0, C.byref(sid))
        if hr < 0:
            raise GenerationError(f'Windows AppContainer creation failed (0x{hr & 0xffffffff:08x}).')
        check(convert_sid(sid, C.byref(sid_text_ptr)), 'read worker identity')
        sid_text = sid_text_ptr.value
        local_free(C.cast(sid_text_ptr, pointer))
        for directory, permission in ((runtime, 'RX'), (inputs, 'RX'), (output, 'M')):
            result = subprocess.run(['icacls', str(directory), '/grant', f'*{sid_text}:(OI)(CI)({permission})'],
                                    capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=30)
            if result.returncode:
                raise GenerationError('Windows could not grant the worker access to its local Blender/job files.')
            acl_paths.append(directory)
        # Inherited Modify permission on D: lacks WRITE_OWNER, which icacls needs
        # to lower the integrity label. Grant only the current host user Full
        # Control on this private output folder; the worker still has Modify.
        identity = subprocess.run(['whoami', '/user', '/fo', 'csv', '/nh'],
            capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
        if identity.returncode:
            raise GenerationError('Windows could not determine the local worker owner.')
        owner_sid = next(csv.reader(identity.stdout.strip().splitlines()))[1]
        result = subprocess.run(['icacls', str(output), '/grant', f'*{owner_sid}:(OI)(CI)F'],
            capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
        if result.returncode:
            raise GenerationError('Windows could not prepare worker output permissions.')
        result = subprocess.run(['icacls', str(output), '/setintegritylevel', '(OI)(CI)L'],
                                capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
        if result.returncode:
            raise GenerationError('Windows could not prepare the isolated output folder.')

        security = SecurityAttributes(C.sizeof(SecurityAttributes), None, True)
        check(create_pipe(C.byref(read_handle), C.byref(write_handle), C.byref(security), 0), 'create worker log pipe')
        check(handle_info(read_handle, 1, 0), 'restrict inherited pipe handles')
        attr_size = C.c_size_t()
        initialize(None, 2, 0, C.byref(attr_size))
        attr_buffer = C.create_string_buffer(attr_size.value)
        attrs = C.cast(attr_buffer, pointer)
        check(initialize(attrs, 2, 0, C.byref(attr_size)), 'initialize worker attributes')
        capabilities = SecurityCapabilities(sid, None, 0, 0)
        check(update(attrs, 0, 0x00020009, C.byref(capabilities), C.sizeof(capabilities), None, None), 'restrict worker capabilities')
        handles = (W.HANDLE * 1)(write_handle.value)
        check(update(attrs, 0, 0x00020002, handles, C.sizeof(handles), None, None), 'limit inherited handles')
        startup = StartupInfoEx()
        startup.info.cb = C.sizeof(StartupInfoEx)
        startup.info.flags = 0x100
        startup.info.stdin = write_handle
        startup.info.stdout = write_handle
        startup.info.stderr = write_handle
        startup.attributes = attrs
        job = check(create_job(None, None), 'create a worker job')
        limits = ExtendedLimits()
        limits.basic.flags = 0x2000 | 0x100 | 0x200 | 0x8  # kill-on-close, memory, one process
        limits.basic.active = 1
        limits.process_memory = limits.job_memory = 2 * 1024 * 1024 * 1024
        check(set_job(job, 9, C.byref(limits), C.sizeof(limits)), 'set worker resource limits')
        temp = output / 'temp'
        temp.mkdir(exist_ok=True)
        environment = {key: os.environ[key] for key in ('SYSTEMROOT', 'WINDIR', 'SYSTEMDRIVE') if key in os.environ}
        environment.update(TEMP=str(temp), TMP=str(temp), APPDATA=str(temp), LOCALAPPDATA=str(temp),
                           USERPROFILE=str(temp), HOME=str(temp), PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='2')
        env_block = C.create_unicode_buffer('\0'.join(f'{key}={value}' for key, value in sorted(environment.items())) + '\0\0')
        cmdline = C.create_unicode_buffer(subprocess.list2cmdline(command))
        flags = 0x00080000 | 0x08000000 | 0x00000400 | 0x4
        check(create_process(command[0], cmdline, None, None, True, flags, env_block,
                             str(inputs), C.byref(startup), C.byref(process)), 'start local Blender in AppContainer')
        check(assign_job(job, process.process), 'assign Blender process limits')

        def drain():
            with log_path.open('wb') as file:
                remaining = 65536
                buffer = C.create_string_buffer(8192)
                size = W.DWORD()
                while read(read_handle, buffer, len(buffer), C.byref(size), None) and size.value:
                    if remaining:
                        chunk = buffer.raw[:size.value][:remaining]
                        file.write(chunk)
                        remaining -= len(chunk)
        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        check(resume(process.thread) != 0xffffffff, 'resume Blender')
        close(write_handle)
        write_handle = W.HANDLE()
        status = wait(process.process, timeout * 1000)
        if status == 258:
            raise GenerationError('Blender exceeded its time limit. Retry this image.')
        check(status == 0, 'wait for Blender')
        code = W.DWORD()
        check(exit_code(process.process, C.byref(code)), 'read Blender exit status')
        completed = True
        return code.value
    finally:
        if process.process and not completed:
            terminate(process.process, 1)
            wait(process.process, 5000)
        if job:
            close(job)
        if write_handle:
            close(write_handle)
        if reader:
            reader.join(timeout=5)
        if read_handle:
            close(read_handle)
        for handle in (process.thread, process.process):
            if handle:
                close(handle)
        if attrs:
            delete_attributes(attrs)
        # Remove only this worker SID's grants, not the user's existing permissions.
        for directory in acl_paths:
            subprocess.run(['icacls', str(directory), '/remove:g', '*' + sid_text],
                           capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=30)
        if sid:
            delete_profile(profile)
            free_sid(sid)
