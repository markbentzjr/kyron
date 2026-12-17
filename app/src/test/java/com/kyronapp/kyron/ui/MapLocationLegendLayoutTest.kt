package com.kyronapp.kyron.ui

import android.view.LayoutInflater
import android.view.View
import android.widget.FrameLayout
import android.widget.TextView
import com.kyronapp.kyron.MainActivity
import com.kyronapp.kyron.R
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class MapLocationLegendLayoutTest {

    @Test
    fun legendNamesSavedAreaAndStartsWithoutDeviceFix() {
        val activity = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        val root = LayoutInflater.from(activity)
            .inflate(R.layout.fragment_map, FrameLayout(activity), false)

        assertNotNull(root.findViewById<View>(R.id.map_location_legend))
        assertEquals(
            "Saved area",
            root.findViewById<TextView>(R.id.map_saved_area_label).text.toString()
        )
        assertEquals(
            "Your location",
            root.findViewById<TextView>(R.id.map_device_location_label).text.toString()
        )
        assertEquals(View.VISIBLE, root.findViewById<View>(R.id.map_saved_area_legend_item).visibility)
        assertEquals(View.GONE, root.findViewById<View>(R.id.map_device_location_legend_item).visibility)
    }
}
