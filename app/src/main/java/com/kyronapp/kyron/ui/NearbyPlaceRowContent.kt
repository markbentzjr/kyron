package com.kyronapp.kyron.ui

import com.kyronapp.kyron.data.Place

internal data class NearbyPlaceRowContent(
    val rank: String,
    val badge: String,
    val placeName: String,
    val metadata: String,
    val trailingAffordance: String
) {
    companion object {
        fun from(label: String, place: Place): NearbyPlaceRowContent {
            val metadata = buildString {
                if (place.date.isNotBlank()) append(Ui.fmtDate(place.date))
                if (place.city.isNotBlank()) {
                    if (isNotEmpty()) append(" · ")
                    append(Ui.titleCase(place.city))
                }
            }.ifBlank { place.bandLabel }

            return NearbyPlaceRowContent(
                rank = label,
                badge = place.badgeText,
                placeName = place.name,
                metadata = metadata,
                trailingAffordance = "→"
            )
        }
    }
}
