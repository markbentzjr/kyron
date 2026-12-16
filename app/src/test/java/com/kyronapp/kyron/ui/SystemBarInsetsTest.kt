package com.kyronapp.kyron.ui

import android.widget.FrameLayout
import androidx.core.graphics.Insets
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

@RunWith(RobolectricTestRunner::class)
class SystemBarInsetsTest {
    @Test
    fun safeInsetsPreserveBasePaddingAndDoNotAccumulate() {
        val root = FrameLayout(RuntimeEnvironment.getApplication()).apply {
            setPadding(10, 20, 30, 40)
        }
        root.applySafeSystemBarInsets()

        val insets = WindowInsetsCompat.Builder()
            .setInsets(
                WindowInsetsCompat.Type.systemBars(),
                Insets.of(1, 12, 3, 20)
            )
            .build()

        ViewCompat.dispatchApplyWindowInsets(root, insets)
        ViewCompat.dispatchApplyWindowInsets(root, insets)

        assertEquals(11, root.paddingLeft)
        assertEquals(32, root.paddingTop)
        assertEquals(33, root.paddingRight)
        assertEquals(60, root.paddingBottom)
    }
}
