import base64
import unittest

from tools.decode_release_keystore import decode_keystore


def pem_block(payload: bytes, label: str = "PKCS12") -> bytes:
    body = base64.b64encode(payload)
    header = b"-----BEGIN " + label.encode() + b"-----\n"
    footer = b"\n-----END " + label.encode() + b"-----\n"
    return header + body + footer


class DecodeReleaseKeystoreTests(unittest.TestCase):
    def test_decodes_base64_raw_jks(self):
        keystore = b"\xfe\xed\xfe\xedtest-jks"

        self.assertEqual(keystore, decode_keystore(base64.b64encode(keystore).decode()))

    def test_decodes_base64_encoded_pem_keystore(self):
        keystore = b"\x30\x82test-pkcs12"
        wrapped = base64.b64encode(pem_block(keystore)).decode()

        self.assertEqual(keystore, decode_keystore(wrapped))

    def test_decodes_direct_pem_keystore(self):
        keystore = b"\x30\x82test-pkcs12"

        self.assertEqual(keystore, decode_keystore(pem_block(keystore).decode()))

    def test_rejects_non_keystore_payload(self):
        payload = base64.b64encode(b"not a keystore").decode()

        with self.assertRaisesRegex(ValueError, "JKS or PKCS12"):
            decode_keystore(payload)

    def test_rejects_malformed_pem(self):
        malformed = "-----BEGIN PKCS12-----\nYWJj\n"

        with self.assertRaisesRegex(ValueError, "PEM"):
            decode_keystore(malformed)


if __name__ == "__main__":
    unittest.main()
