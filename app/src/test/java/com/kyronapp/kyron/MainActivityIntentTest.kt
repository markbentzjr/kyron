package com.kyronapp.kyron

import android.content.Intent
import org.junit.Assert.assertSame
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
}
