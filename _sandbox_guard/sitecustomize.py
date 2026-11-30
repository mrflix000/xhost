
import os, sys, site
_ALLOW_SUB = os.environ.pop("SANDBOX_ALLOW_SUBPROCESS", "0") == "1"
_USER = os.environ.pop("SANDBOX_USER_DIR", None)
_DENY = os.environ.pop("SANDBOX_DENY_DIR", None)
if _USER:
    _USER = os.path.realpath(_USER)
    _DENY = os.path.realpath(_DENY) if _DENY else None
    _roots = set()
    def _add(p):
        try:
            if not p or not os.path.exists(p):
                return
            r = os.path.realpath(p)
            # لا نسمح بأي مجلد يحتوي على ملفات البوت نفسه
            if _DENY and (_DENY == r or _DENY.startswith(r.rstrip(os.sep) + os.sep)):
                return
            if r == os.sep:
                return
            _roots.add(r)
        except Exception:
            pass
    for _p in list(sys.path):
        _add(_p)
    for _p in (sys.prefix, sys.base_prefix, sys.exec_prefix,
               "/usr/lib", "/usr/local/lib", "/lib", "/usr/share/zoneinfo",
               "/usr/share/ca-certificates", "/etc/ssl", "/etc/pki", "/etc/ca-certificates",
               "/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/localtime",
               "/etc/os-release", "/etc/mime.types", "/proc/self", "/proc/cpuinfo", "/proc/meminfo",
               "/proc/sys/kernel/random", "/dev/null", "/dev/urandom", "/dev/random", "/dev/zero",
               "/sys/devices/system/cpu"):
        _add(_p)
    try:
        _add(site.getusersitepackages())
    except Exception:
        pass
    _add(os.environ.get("SSL_CERT_FILE"))
    _add(os.environ.get("SSL_CERT_DIR"))

    def _inside(real, root):
        return real == root or real.startswith(root + os.sep)

    def _ok(path):
        try:
            if isinstance(path, int) or path is None:
                return True
            p = os.fsdecode(path)
            if not os.path.isabs(p):
                p = os.path.join(os.getcwd(), p)
            real = os.path.realpath(p)
        except Exception:
            return False
        if _inside(real, _USER):
            return True
        for r in _roots:
            if _inside(real, r):
                return True
        return False

    _PATH_EVENTS = {
        "os.listdir", "os.scandir", "os.remove", "os.rename", "os.rmdir", "os.mkdir",
        "os.chmod", "os.chown", "os.symlink", "os.link", "os.truncate", "os.utime",
        "os.chdir", "os.readlink", "glob.glob", "glob.glob/2",
        "shutil.copyfile", "shutil.copymode", "shutil.copystat", "shutil.copytree",
        "shutil.move", "shutil.rmtree", "shutil.make_archive", "shutil.unpack_archive",
    }
    _EXEC_EVENTS = {
        "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn",
    }
    _ALWAYS_BLOCK = {"ctypes.dlopen", "ctypes.dlsym", "cffi.dlopen", "ctypes.addressof"}

    def _hook(event, args):
        if event == "open":
            if not _ok(args[0]):
                raise PermissionError("blocked by sandbox")
        elif event in _PATH_EVENTS:
            for a in args[:2]:
                if isinstance(a, (str, bytes, os.PathLike)) and not _ok(a):
                    raise PermissionError("blocked by sandbox")
        elif event in _EXEC_EVENTS:
            if not _ALLOW_SUB:
                raise PermissionError("blocked by sandbox")
        elif event in _ALWAYS_BLOCK:
            raise PermissionError("blocked by sandbox")

    sys.addaudithook(_hook)
