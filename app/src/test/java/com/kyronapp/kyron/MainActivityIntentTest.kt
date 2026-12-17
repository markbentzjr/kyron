package com.kyronapp.kyron

import android.graphics.drawable.TransitionDrawable
import android.content.Intent
import android.view.View
import android.widget.TextView
import androidx.core.content.ContextCompat
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class MainActivityIntentTest {

    @Test
    fun onNewIntentUpdatesTheStoredIntent() {
        val activity = Robolectric.buildActivity(MainActivity::class.java).get()
        val incoming = Intent().putExtra("unrelated", "new-intent")

        activity.javaClass.getDeclaredMethod(
            "onNewIntent",
            Intent::class.java
        ).apply {
            isAccessible = true
            invoke(activity, incoming)
        }

        assertSame(incoming, activity.intent)
    }

    @Test
    fun selectedTabUsesPillWithoutDockUnderline() {
        val activity = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        activity.selectTab(2)

        val mapTab = activity.findViewById<TextView>(R.id.tab_map)
        val selectedColor = ContextCompat.getColor(activity, R.color.kyron_primary)
        assertEquals(selectedColor, mapTab.currentTextColor)
        assertEquals(selectedColor, mapTab.compoundDrawableTintList?.defaultColor)
        assertTrue(mapTab.background is TransitionDrawable)

        val underlineId = activity.resources.getIdentifier(
            "dock_indicator",
            "id",
            activity.packageName
        )
        assertNull(activity.findViewById<View>(underlineId))
    }
}
