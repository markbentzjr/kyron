package com.kyronapp.kyron.ui

import com.kyronapp.kyron.data.Place
import org.junit.Assert.assertEquals
import org.junit.Test

class NearbyPlaceRowContentTest {

    @Test
    fun contentKeepsRankBadgeNameAndInspectionMetadata() {
        val place = Place(
            id = "publix-165",
            name = "Publix #165 Grocery",
            address = "411 Green Springs Hwy",
            city = "homewood",
            zip = "35209",
            county = "Jefferson",
            score = 100,
            date = "2026-11-12",
            source = "Jefferson County Dept. of Health"
        )

        val content = NearbyPlaceRowContent.from("Best place", place)

        assertEquals("Best place", content.rank)
        assertEquals("100", content.badge)
        assertEquals("Publix #165 Grocery", content.placeName)
        assertEquals("Nov 12, 2026 · Homewood", content.metadata)
    }

    @Test
    fun contentIncludesTrailingNavigationAffordance() {
        val place = Place(
            id = "publix-165",
            name = "Publix #165 Grocery",
            address = "411 Green Springs Hwy",
            city = "homewood",
            zip = "35209",
            county = "Jefferson",
            score = 100,
            date = "2026-11-12",
            source = "Jefferson County Dept. of Health"
        )

        val content = NearbyPlaceRowContent.from("Best place", place)

        assertEquals("→", content.trailingAffordance)
    }
}
