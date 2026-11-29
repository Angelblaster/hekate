/*
 * Host-side check of lv_font_korean.c against a generated res.pak.
 * Maps res.pak at NYX_RES_ADDR (0xEE000000) like Nyx does, then exercises the
 * real lookup code. Build/run: see tools/korean_font/README (host test).
 */
#include <stdio.h>
#include <sys/mman.h>

#include "../../bdk/libs/lvgl/lv_fonts/lv_font_korean.c"

static void dump(const lv_font_t *f, uint32_t cp)
{
	int16_t w = f->get_width(f, cp);
	const uint8_t *bm = f->get_bitmap(f, cp);
	printf("U+%04X w=%d bitmap=%s\n", cp, w, bm ? "ok" : "NULL");
	if (!bm)
		return;
	int rb = (w * 4 + 7) / 8;
	for (int y = 0; y < (int)f->h_px; y++)
	{
		for (int x = 0; x < w; x++)
		{
			int v = (bm[y * rb + (x >> 1)] >> ((x & 1) ? 0 : 4)) & 0xF;
			putchar(" .:-=+*#%@@@@@@@"[v]);
		}
		putchar('\n');
	}
}

int main(int argc, char **argv)
{
	FILE *fp = fopen(argv[1], "rb");
	if (!fp)
		return 3;
	void *p = mmap((void *)NYX_RES_ADDR, 16 * 1024 * 1024, PROT_READ | PROT_WRITE,
		MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
	if (p != (void *)NYX_RES_ADDR)
		return 2;
	fread(p, 1, 16 * 1024 * 1024, fp);
	fclose(fp);

	printf("available=%d\n", lv_font_korean_available());
	dump(&korean_20, 0xD55C); /* 한 */
	dump(&korean_30, 0xAE00); /* 글 */
	printf("first=%d last=%d missing(U+AC02)=%d ascii=%d\n",
		korean_20.get_width(&korean_20, 0xAC00), korean_20.get_width(&korean_20, 0xD79D),
		korean_20.get_width(&korean_20, 0xAC02), korean_20.get_width(&korean_20, 'A'));

	/* Every listed glyph must be found by the binary search. */
	int bad = 0;
	for (int i = 0; i < KOREAN_GLYPH_CNT; i++)
		if (_korean_find(&korean_20, korean_20.unicode_list[i]) != i ||
		    _korean_find(&korean_30, korean_30.unicode_list[i]) != i)
			bad++;
	printf("lookup mismatches=%d\n", bad);

	((uint8_t *)p)[KOREAN_RES_BASE] = 'X'; /* Corrupt magic -> must be rejected. */
	printf("available after corrupt=%d\n", lv_font_korean_available());
	return bad;
}
