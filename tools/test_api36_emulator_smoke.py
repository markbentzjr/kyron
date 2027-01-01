import unittest
import xml.etree.ElementTree as ET

from tools.api36_emulator_smoke import (
    application_fatal_lines,
    nodes,
    notification_channel_ready,
    parse_bounds,
    permission_granted,
    sync_worker_succeeded,
    system_job_service_registered,
)


class Api36EmulatorSmokeParsingTests(unittest.TestCase):
    def test_parse_uiautomator_bounds(self):
        self.assertEqual((10, 20, 110, 220), parse_bounds("[10,20][110,220]"))
        with self.assertRaises(ValueError):
            parse_bounds("10,20")

    def test_permission_granted_requires_exact_true_value(self):
        dump = """
        android.permission.POST_NOTIFICATIONS: granted=true, flags=[ USER_SET]
        android.permission.ACCESS_FINE_LOCATION: granted=false, flags=[]
        """
        self.assertTrue(permission_granted(dump, "android.permission.POST_NOTIFICATIONS"))
        self.assertFalse(permission_granted(dump, "android.permission.ACCESS_FINE_LOCATION"))
        self.assertFalse(permission_granted(dump, "android.permission.ACCESS_COARSE_LOCATION"))

    def test_sync_worker_success_log_detection(self):
        line = (
            "I WM-WorkerWrapper: Worker result SUCCESS for Work "
            "[ id=598c69d2, tags={ com.kyronapp.kyron.worker.SyncWorker } ]"
        )
        self.assertTrue(sync_worker_succeeded(line))
        self.assertFalse(sync_worker_succeeded(line.replace("SUCCESS", "RETRY")))
        self.assertFalse(sync_worker_succeeded("com.kyronapp.kyron.worker.SyncWorker"))

    def test_system_job_service_registration_detection(self):
        component = "0-ComponentInfo{com.kyronapp.kyron/androidx.work.impl.background.systemjob.SystemJobService}"
        self.assertTrue(system_job_service_registered(component))
        self.assertFalse(system_job_service_registered(component.replace("com.kyronapp.kyron", "com.example")))

    def test_nodes_match_resource_id_suffix_and_exact_text(self):
        root = ET.fromstring(
            """<hierarchy><node text="Allow" resource-id="com.android.permissioncontroller:id/permission_allow_button" clickable="true" bounds="[0,0][10,10]" /></hierarchy>"""
        )
        self.assertEqual(1, len(nodes(root, rid="permission_allow_button", text="Allow", clickable=True)))
        self.assertEqual(0, len(nodes(root, rid="permission_allow_button", text="Don’t allow", clickable=True)))

    def test_notification_channel_ready_requires_unblocked_app_and_live_channel(self):
        dump = "\n".join(
            [
                "      AppSettings: com.kyronapp.kyron (10226) importance=DEFAULT userSet=true",
                "        NotificationChannel{mId='health_alerts', mName=Hea..., mImportance=3, mDeleted=false, mGroup='null'}",
                "      AppSettings: com.example.other (10227) importance=DEFAULT userSet=false",
            ]
        )
        self.assertTrue(notification_channel_ready(dump))
        self.assertFalse(notification_channel_ready(dump.replace("importance=DEFAULT", "importance=NONE", 1)))
        self.assertFalse(notification_channel_ready(dump.replace("mImportance=3", "mImportance=0")))
        self.assertFalse(notification_channel_ready(dump.replace("mDeleted=false", "mDeleted=true")))
        self.assertFalse(notification_channel_ready("AppSettings: com.example.other (10227) importance=DEFAULT"))

    def test_fatal_detection_uses_the_application_process_not_shell_tooling(self):
        shell_tool_crash = "\n".join(
            [
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: FATAL EXCEPTION: main",
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: PID: 5352",
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: java.lang.IllegalStateException: UiAutomationService already registered!",
            ]
        )
        app_crash = "\n".join(
            [
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: FATAL EXCEPTION: main",
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: Process: com.kyronapp.kyron, PID: 5352",
                "12-31 20:28:03.993 5352 5352 E AndroidRuntime: java.lang.IllegalStateException: broken",
            ]
        )

        self.assertEqual([], application_fatal_lines(shell_tool_crash))
        self.assertEqual(1, len(application_fatal_lines(app_crash)))


if __name__ == "__main__":
    unittest.main()
