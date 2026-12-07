import unittest

from lib.paymos_core import sign_webhook, verify_webhook


class PaymosCoreTest(unittest.TestCase):
    def test_sign_and_verify_valid(self):
        secret = "whsec_sublime_test_01"
        body = '{"eventId":"evt_1","eventType":"invoice.paid"}'
        ts = 1796590000
        hdr = sign_webhook(body, secret, ts)
        self.assertTrue(hdr.startswith(f"t={ts},v1="))
        self.assertTrue(verify_webhook(body, hdr, secret, now=ts + 15))

    def test_dual_v1_secret_rotation(self):
        secret = "whsec_new_secret"
        body = '{"eventId":"evt_2","eventType":"invoice.paid"}'
        ts = 1796590000
        old_v1 = sign_webhook(body, "whsec_old_secret", ts).split("v1=")[1]
        new_v1 = sign_webhook(body, secret, ts).split("v1=")[1]
        hdr = f"t={ts},v1={old_v1},v1={new_v1}"
        self.assertTrue(verify_webhook(body, hdr, secret, now=ts + 5))

    def test_rejects_tampered_expired_malformed(self):
        secret = "whsec_sublime_test_01"
        body = '{"eventId":"evt_1"}'
        ts = 1796590000
        hdr = sign_webhook(body, secret, ts)
        self.assertFalse(verify_webhook(body + " ", hdr, secret, now=ts + 5))
        self.assertFalse(verify_webhook(body, hdr, secret, now=ts + 400))
        self.assertFalse(verify_webhook(body, "malformed", secret, now=ts))
        self.assertFalse(verify_webhook(body, hdr, "", now=ts))


if __name__ == "__main__":
    unittest.main()
