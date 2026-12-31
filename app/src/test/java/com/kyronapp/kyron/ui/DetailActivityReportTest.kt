package com.kyronapp.kyron.ui

import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.pm.ResolveInfo
import android.os.Looper
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import com.kyronapp.kyron.KyronApplication
import com.kyronapp.kyron.R
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.SQLiteMode
import org.robolectric.shadows.ShadowDialog
import java.io.File

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
@SQLiteMode(SQLiteMode.Mode.NATIVE)
class DetailActivityReportTest {

    @Test
    fun reportActionExplainsAgencyAndShowsCopyableFallbackWithSelectedInspectionDate() {
        writeSeed()
        val activity = launchDetail()
        val explainer = activity.findViewById<TextView>(R.id.d_report_explainer)

        assertEquals(View.VISIBLE, activity.findViewById<View>(R.id.d_report_card).visibility)
        assertTrue(explainer.text.toString().contains("Mobile County Health Department"))
        assertTrue(explainer.text.toString().contains("Nothing is sent automatically"))

        val chips = activity.findViewById<LinearLayout>(R.id.d_history_chips)
        assertEquals(2, chips.childCount)
        chips.getChildAt(1).performClick()
        pump(500)
        activity.findViewById<Button>(R.id.d_report).performClick()
        pump(500)

        val dialog = ShadowDialog.getLatestDialog()
        assertNotNull(dialog)
        assertTrue(dialog.isShowing)
        val message = dialog.findViewById<TextView>(android.R.id.message).text.toString()
        assertTrue(message.contains("no app that can open the report"))
        assertTrue(message.contains("Place identifier: report_place"))
        assertTrue(message.contains("Source agency: Mobile County Health Department"))
        assertTrue(message.contains("Source ID: MCHD"))
        assertTrue(message.contains("Inspection date shown: 6/1/2026"))
        assertTrue(message.contains("Result shown: Score 84"))
        assertTrue(message.contains("Kyron did not send it automatically"))

        dialog.findViewById<Button>(android.R.id.button1).performClick()
        pump(300)
        val clipboard = activity.getSystemService(android.content.Context.CLIPBOARD_SERVICE)
            as android.content.ClipboardManager
        val copied = clipboard.primaryClip?.getItemAt(0)?.text?.toString().orEmpty()
        assertTrue(copied.contains("Possible inspection listing correction: Report Test Diner"))
        assertTrue(copied.contains("Inspection date shown: 6/1/2026"))
    }

    @Test
    fun reportActionOpensAChooserWithEditableReportWhenAShareTargetExists() {
        writeSeed()
        installShareTarget()
        val activity = launchDetail()

        activity.findViewById<Button>(R.id.d_report).performClick()
        pump(500)

        val chooser = shadowOf(activity).nextStartedActivity
        assertNotNull(chooser)
        assertEquals(Intent.ACTION_CHOOSER, chooser.action)
        assertEquals(
            activity.getString(R.string.report_chooser_title),
            chooser.getStringExtra(Intent.EXTRA_TITLE)
        )
        @Suppress("DEPRECATION")
        val send = chooser.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)
        assertNotNull(send)
        assertEquals(Intent.ACTION_SEND, send!!.action)
        assertEquals("text/plain", send.type)
        assertNull(send.getStringArrayExtra(Intent.EXTRA_EMAIL))
        assertEquals(
            "Possible inspection listing correction: Report Test Diner",
            send.getStringExtra(Intent.EXTRA_SUBJECT)
        )
        val body = send.getStringExtra(Intent.EXTRA_TEXT).orEmpty()
        assertTrue(body.contains("What is wrong with this listing?"))
        assertTrue(body.contains("Inspection date shown: 9/1/2026"))
        assertNull(ShadowDialog.getLatestDialog())
    }

    private fun launchDetail(): DetailActivity {
        val context = RuntimeEnvironment.getApplication()
        val intent = Intent(context, DetailActivity::class.java)
            .putExtra(DetailActivity.EXTRA_PLACE_ID, "report_place")
        val controller = Robolectric.buildActivity(DetailActivity::class.java, intent).setup()
        val activity = controller.get()
        assertTrue(
            "detail did not render the seeded place",
            pumpUntil(5_000) {
                activity.findViewById<TextView>(R.id.d_name).text?.toString() == "Report Test Diner"
            }
        )
        return activity
    }

    private fun installShareTarget() {
        val context = RuntimeEnvironment.getApplication()
        val report = PlaceReport(subject = "", body = "", agencyName = "")
        val target = ResolveInfo().apply {
            activityInfo = ActivityInfo().apply {
                packageName = "com.example.mail"
                name = "com.example.mail.ComposeActivity"
                exported = true
            }
        }
        shadowOf(context.packageManager).addResolveInfoForIntent(
            PlaceReportSharer.sendIntent(report),
            target
        )
    }

    private fun writeSeed() {
        val context = RuntimeEnvironment.getApplication() as KyronApplication
        val inspections = JSONArray()
            .put(JSONObject().put("s", 91).put("d", "9/1/2026"))
            .put(JSONObject().put("s", 84).put("d", "6/1/2026"))
        val place = JSONObject()
            .put("id", "report_place")
            .put("n", "Report Test Diner")
            .put("a", "100 Main St")
            .put("c", "Mobile")
            .put("z", "36602")
            .put("ct", "Mobile")
            .put("s", 91)
            .put("d", "9/1/2026")
            .put("src", "MCHD")
            .put("st", "AL")
            .put("insp", inspections)
        File(context.filesDir, "places_seed_geocoded.json")
            .writeText(JSONArray().put(place).toString())
        runBlocking { context.repository.load() }
    }

    private fun pump(ms: Long) {
        val end = System.currentTimeMillis() + ms
        while (System.currentTimeMillis() < end) {
            shadowOf(Looper.getMainLooper()).idle()
            Thread.sleep(25)
        }
        shadowOf(Looper.getMainLooper()).idle()
    }

    private fun pumpUntil(timeoutMs: Long, condition: () -> Boolean): Boolean {
        val end = System.currentTimeMillis() + timeoutMs
        while (System.currentTimeMillis() < end) {
            shadowOf(Looper.getMainLooper()).idle()
            if (condition()) return true
            Thread.sleep(50)
        }
        shadowOf(Looper.getMainLooper()).idle()
        return condition()
    }
}
