"""Synthetic tests for AC-11 B1 Windows API account-identity hardening.

These tests exercise `owner_sign_delegation_certificate.verify_windows_account_identity`
and its ctypes Windows API declarations WITHOUT touching the owner private key
and WITHOUT performing any real signing. All Windows API calls are replaced with
mocks; `ctypes.get_last_error()` is controlled explicitly.

Run:  py test_windows_account_identity.py   (or via unittest discovery)
"""
import ctypes
import ctypes.wintypes as wtypes
import struct
import unittest
from unittest.mock import MagicMock, patch

import owner_sign_delegation_certificate as mod

EXPECTED_ACCOUNT = mod.EXPECTED_ACCOUNT  # DESKTOP-CSDV6UO\HYBRID_Research
ERROR_INSUFFICIENT_BUFFER = 122


def _write_fake_token_user(buf, sid=0x1234):
    """Write a fake _TOKEN_USER (Sid non-NULL) into a ctypes string buffer."""
    # _SID_AND_ATTRIBUTES: Sid(c_void_p, 8) + Attributes(DWORD, 4) + pad -> 16
    # _TOKEN_USER: User(_SID_AND_ATTRIBUTES) at offset 0 -> 16 bytes
    data = struct.pack("<QI", sid, 0).ljust(16, b"\x00")
    src = (ctypes.c_char * len(data)).from_buffer_copy(data)
    ctypes.memmove(buf, src, len(data))


def _mutate_dword_byref(byref_obj, value):
    """Mutate a DWORD reached through ctypes.byref (simulates the API writing
    ReturnLength / cchName / cchReferencedDomainName)."""
    ctypes.cast(byref_obj, ctypes.POINTER(wtypes.DWORD)).contents.value = value


def _make_gt_side_effect():
    """GetTokenInformation side-effect callable:
    call 1 = sizing (False, ERROR_INSUFFICIENT_BUFFER, sets needed),
    call 2 = read (True, writes fake _TOKEN_USER)."""
    state = {"n": 0}

    def gt(*args):
        state["n"] += 1
        if state["n"] == 1:
            _mutate_dword_byref(args[4], 128)  # needed = buffer size
            return False
        _write_fake_token_user(args[2], sid=0x1234)  # non-NULL SID
        return True

    return gt


def _make_lookup_side_effect(read_lookup_fn):
    """LookupAccountSidW side-effect callable:
    call 1 = sizing (False, ERROR_INSUFFICIENT_BUFFER, sets name/domain sizes),
    call 2 = read (True, resolves account via read_lookup_fn)."""
    state = {"n": 0}

    def lookup(*args):
        state["n"] += 1
        if state["n"] == 1:
            _mutate_dword_byref(args[3], 64)   # cchName
            _mutate_dword_byref(args[5], 64)   # cchReferencedDomainName
            return False
        return read_lookup_fn(*args)

    return lookup


class _DllPatcher:
    """Context manager that patches mod._KERNEL32/_ADVAPI32/_SECUR32 with
    configured MagicMocks and restores the real declared objects on exit."""

    def __init__(self, km, am, sm):
        self.km, self.am, self.sm = km, am, sm

    def __enter__(self):
        self._p1 = patch.object(mod, "_KERNEL32", self.km)
        self._p2 = patch.object(mod, "_ADVAPI32", self.am)
        self._p3 = patch.object(mod, "_SECUR32", self.sm)
        self._p1.start(); self._p2.start(); self._p3.start()
        return self

    def __exit__(self, *exc):
        self._p3.stop(); self._p2.stop(); self._p1.stop()


def _success_dlls(read_lookup_fn):
    km = MagicMock()
    am = MagicMock()
    sm = MagicMock()
    km.GetCurrentProcess.return_value = wtypes.HANDLE(0x1)
    am.OpenProcessToken.return_value = True
    am.GetTokenInformation.side_effect = _make_gt_side_effect()
    am.LookupAccountSidW.side_effect = _make_lookup_side_effect(read_lookup_fn)
    km.CloseHandle.return_value = True
    return km, am, sm


def _open_process_token_fails_dlls():
    km = MagicMock()
    am = MagicMock()
    sm = MagicMock()
    km.GetCurrentProcess.return_value = wtypes.HANDLE(0x1)
    am.OpenProcessToken.return_value = False
    km.CloseHandle.return_value = True
    return km, am, sm


def _token_info_unexpected_error_dlls():
    km = MagicMock()
    am = MagicMock()
    sm = MagicMock()
    km.GetCurrentProcess.return_value = wtypes.HANDLE(0x1)
    am.OpenProcessToken.return_value = True
    am.GetTokenInformation.return_value = False  # unexpected error, not INSUFFICIENT_BUFFER
    km.CloseHandle.return_value = True
    return km, am, sm


class TestWindowsApiDeclarations(unittest.TestCase):
    """Correct argtypes/restype for every Windows API function used."""

    def test_pointer_sized_handle(self):
        # HANDLE must be pointer-sized (c_void_p, 8 bytes on 64-bit Windows).
        self.assertIs(wtypes.HANDLE, ctypes.c_void_p)
        self.assertEqual(ctypes.sizeof(wtypes.HANDLE),
                         ctypes.sizeof(ctypes.c_void_p))
        self.assertEqual(ctypes.sizeof(wtypes.HANDLE), 8)

    def test_get_current_process_prototype(self):
        f = mod._KERNEL32.GetCurrentProcess
        self.assertEqual(f.argtypes, [])
        self.assertIs(f.restype, wtypes.HANDLE)

    def test_open_process_token_prototype(self):
        f = mod._ADVAPI32.OpenProcessToken
        self.assertEqual(
            f.argtypes,
            [wtypes.HANDLE, wtypes.DWORD, ctypes.POINTER(wtypes.HANDLE)],
        )
        self.assertIs(f.restype, wtypes.BOOL)

    def test_get_token_information_prototype(self):
        f = mod._ADVAPI32.GetTokenInformation
        self.assertEqual(
            f.argtypes,
            [wtypes.HANDLE, wtypes.DWORD, ctypes.c_void_p, wtypes.DWORD,
             ctypes.POINTER(wtypes.DWORD)],
        )
        self.assertIs(f.restype, wtypes.BOOL)

    def test_lookup_account_sid_w_prototype(self):
        f = mod._ADVAPI32.LookupAccountSidW
        self.assertEqual(
            f.argtypes,
            [ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_wchar_p,
             ctypes.POINTER(wtypes.DWORD), ctypes.c_wchar_p,
             ctypes.POINTER(wtypes.DWORD), ctypes.POINTER(wtypes.DWORD)],
        )
        self.assertIs(f.restype, wtypes.BOOL)

    def test_close_handle_prototype(self):
        f = mod._KERNEL32.CloseHandle
        self.assertEqual(f.argtypes, [wtypes.HANDLE])
        self.assertIs(f.restype, wtypes.BOOL)

    def test_get_user_name_ex_w_prototype(self):
        f = mod._SECUR32.GetUserNameExW
        self.assertEqual(
            f.argtypes,
            [wtypes.DWORD, ctypes.c_wchar_p, ctypes.POINTER(wtypes.DWORD)],
        )
        # Microsoft documents GetUserNameExW as returning BOOLEAN, a one-byte
        # type (ctypes.c_ubyte), NOT BOOL (four bytes).
        self.assertIs(f.restype, ctypes.c_ubyte)

    def test_get_user_name_ex_w_boolean_return_type_is_one_byte(self):
        # BOOLEAN must be exactly one byte; a four-byte BOOL would misread the
        # return value and corrupt the fail-closed identity decision.
        f = mod._SECUR32.GetUserNameExW
        self.assertIs(f.restype, ctypes.c_ubyte)
        self.assertIsNot(f.restype, wtypes.BOOL)
        self.assertEqual(ctypes.sizeof(ctypes.c_ubyte), 1)
        self.assertEqual(ctypes.sizeof(f.restype), 1)


class TestIdentityLookup(unittest.TestCase):
    """Behaviour of verify_windows_account_identity with mocked APIs."""

    def test_identity_lookup_success(self):
        def read_lookup(system, sid, name, name_n, domain, domain_n, use):
            name.value = "HYBRID_Research"
            domain.value = "DESKTOP-CSDV6UO"
            return True

        km, am, sm = _success_dlls(read_lookup)
        gle = MagicMock(
            side_effect=[ERROR_INSUFFICIENT_BUFFER, ERROR_INSUFFICIENT_BUFFER])
        with _DllPatcher(km, am, sm), patch("ctypes.get_last_error", gle):
            result = mod.verify_windows_account_identity()
        self.assertEqual(result, EXPECTED_ACCOUNT)
        # ctypes.get_last_error() must be consulted for the two sizing calls.
        self.assertEqual(gle.call_count, 2)

    def test_identity_lookup_failure_open_process_token(self):
        km, am, sm = _open_process_token_fails_dlls()
        with _DllPatcher(km, am, sm), \
             patch("ctypes.get_last_error", MagicMock(return_value=5)):  # Access Denied
            with self.assertRaises(SystemExit):
                mod.verify_windows_account_identity()

    def test_identity_lookup_failure_unexpected_token_error(self):
        """Fail closed: GetTokenInformation sizing reports a non-insufficient
        buffer error -> abort, no weaker identity fallback is accepted."""
        km, am, sm = _token_info_unexpected_error_dlls()
        with _DllPatcher(km, am, sm), \
             patch("ctypes.get_last_error", MagicMock(return_value=5)):
            with self.assertRaises(SystemExit):
                mod.verify_windows_account_identity()

    def test_unauthorized_account_rejection(self):
        def read_lookup(system, sid, name, name_n, domain, domain_n, use):
            name.value = "OtherUser"
            domain.value = "DESKTOP-OTHER"
            return True

        km, am, sm = _success_dlls(read_lookup)
        gle = MagicMock(
            side_effect=[ERROR_INSUFFICIENT_BUFFER, ERROR_INSUFFICIENT_BUFFER])
        with _DllPatcher(km, am, sm), patch("ctypes.get_last_error", gle):
            with self.assertRaises(SystemExit):
                mod.verify_windows_account_identity()


if __name__ == "__main__":
    unittest.main()
