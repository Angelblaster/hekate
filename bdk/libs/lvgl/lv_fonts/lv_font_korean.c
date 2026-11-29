/*
 * Korean (Hangul) font extension for Nyx.
 *
 * Glyph data (unicode list, descriptors and 4bpp bitmaps) lives in res.pak,
 * appended by tools/korean_font/gen_korean_font.py, which also generates
 * lv_font_korean_data.h with the offsets. The fonts are chained after
 * interui_20/30 (and ubuntu_mono) in lv_font_builtin_init().
 */

#include "../lv_misc/lv_font.h"
#include <memory_map.h>

#if USE_KOREAN_FONT != 0

#include "lv_font_korean_data.h"

/* unicode_list is sorted, so use a binary search instead of LVGL's linear sparse lookup. */
static int32_t _korean_find(const lv_font_t *font, uint32_t letter)
{
	if (letter < font->unicode_first || letter > font->unicode_last)
		return -1;

	const uint32_t *list = font->unicode_list;
	int32_t lo = 0;
	int32_t hi = font->glyph_cnt - 1;
	while (lo <= hi)
	{
		int32_t mid = (lo + hi) >> 1;
		uint32_t cp = list[mid];
		if (cp == letter)
			return mid;
		if (cp < letter)
			lo = mid + 1;
		else
			hi = mid - 1;
	}

	return -1;
}

static const uint8_t *_korean_get_bitmap(const lv_font_t *font, uint32_t letter)
{
	int32_t idx = _korean_find(font, letter);
	if (idx < 0)
		return NULL;

	return &font->glyph_bitmap[font->glyph_dsc[idx].glyph_index];
}

static int16_t _korean_get_width(const lv_font_t *font, uint32_t letter)
{
	int32_t idx = _korean_find(font, letter);
	if (idx < 0)
		return -1;

	return font->glyph_dsc[idx].w_px;
}

/* res.pak must carry the matching Korean data (magic + glyph count), otherwise the
 * fonts are not chained and Nyx simply shows no Hangul instead of garbage. */
bool lv_font_korean_available(void)
{
	const uint8_t *hdr = (const uint8_t *)(NYX_RES_ADDR + KOREAN_RES_BASE);
	static const char magic[8] = { 'N', 'Y', 'X', 'K', 'O', 'R', '0', '1' };

	for (uint32_t i = 0; i < sizeof(magic); i++)
		if (hdr[i] != (uint8_t)magic[i])
			return false;

	uint32_t cnt = hdr[8] | (hdr[9] << 8) | (hdr[10] << 16) | ((uint32_t)hdr[11] << 24);

	return cnt == KOREAN_GLYPH_CNT;
}

lv_font_t korean_20 =
{
	.unicode_first = KOREAN_UNICODE_FIRST,
	.unicode_last  = KOREAN_UNICODE_LAST,
	.h_px          = KOREAN_20_H_PX,
	.glyph_bitmap  = (const uint8_t *)(NYX_RES_ADDR + KOREAN_20_BITMAP_OFF),
	.glyph_dsc     = (const lv_font_glyph_dsc_t *)(NYX_RES_ADDR + KOREAN_20_DSC_OFF),
	.unicode_list  = (const uint32_t *)(NYX_RES_ADDR + KOREAN_20_LIST_OFF),
	.glyph_cnt     = KOREAN_GLYPH_CNT,
	.get_bitmap    = _korean_get_bitmap,
	.get_width     = _korean_get_width,
	.bpp           = 4,
	.monospace     = 0,
	.next_page     = NULL,
};

lv_font_t korean_30 =
{
	.unicode_first = KOREAN_UNICODE_FIRST,
	.unicode_last  = KOREAN_UNICODE_LAST,
	.h_px          = KOREAN_30_H_PX,
	.glyph_bitmap  = (const uint8_t *)(NYX_RES_ADDR + KOREAN_30_BITMAP_OFF),
	.glyph_dsc     = (const lv_font_glyph_dsc_t *)(NYX_RES_ADDR + KOREAN_30_DSC_OFF),
	.unicode_list  = (const uint32_t *)(NYX_RES_ADDR + KOREAN_30_LIST_OFF),
	.glyph_cnt     = KOREAN_GLYPH_CNT,
	.get_bitmap    = _korean_get_bitmap,
	.get_width     = _korean_get_width,
	.bpp           = 4,
	.monospace     = 0,
	.next_page     = NULL,
};

#endif /* USE_KOREAN_FONT */
