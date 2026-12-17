package com.kyronapp.kyron.ui

import java.util.Locale

/** The map only offers Browse when the active region has no mappable places. */
internal object MapEmptyStatePolicy {
    fun shouldShowBrowseFallback(mappedCount: Int): Boolean = mappedCount <= 0

    fun mappedEmptyStatus(mappedCount: Int, regionName: String): String =
        String.format(
            Locale.getDefault(),
            "%,d places mapped in %s",
            mappedCount.coerceAtLeast(0),
            regionName
        )
}
