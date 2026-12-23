/*
 * C practice 1: bit manipulation (register-style)
 *
 * Fill in every TODO, then build and run:
 *     gcc -Wall -Wextra -std=c11 bits.c -o bits && ./bits
 * Each assert that fails stops the program and prints its line number.
 * When everything passes you'll see "All bit tests passed."
 */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

/* ---- Part A: single-bit macros ---------------------------------------
 * r is a uint32_t "register", n is a bit number 0..31.
 * Hint: build every one from BIT(n). Wrap arguments in parentheses.     */
#define BIT(n)            (1u << (n))
#define SET_BIT(r, n)     (r |= BIT(n))
#define CLEAR_BIT(r, n)   (r &= ~BIT(n))
#define TOGGLE_BIT(r, n)  (r ^= BIT(n))
#define READ_BIT(r, n)    ((r == (r | BIT(n))) ? 1 : 0)

/* ---- Part B: multi-bit fields ----------------------------------------
 * A "field" is `width` bits starting at bit `pos`, e.g. a 3-bit MODE
 * field at bits 4..6. Real peripheral registers are full of these.     */

/* Return a mask with `width` ones starting at bit `pos`.
 * mask(4, 3) == 0b0111_0000 == 0x70                                    */
uint32_t mask(int pos, int width)
{
	uint32_t m = (~0U >> (32U - width)) << pos;
	return m;
}

/* Return `reg` with the field at pos/width replaced by `value`,
 * leaving every other bit unchanged. Ignore bits of `value` that
 * don't fit in the field.                                              */
uint32_t set_field(uint32_t reg, int pos, int width, uint32_t value)
{
	uint32_t m = mask(pos, width);
	reg &= ~m;
	reg |= (value << pos) & m;
    return reg;
}

/* Return the value stored in the field at pos/width.                   */
uint32_t get_field(uint32_t reg, int pos, int width)
{
	uint32_t r = reg >> pos;
	uint32_t m = mask(0, width);
	r &= m;
    return r;
}

/* ---- Part C: counting -------------------------------------------------*/

/* Return how many bits are 1 in x. Use a loop (no compiler builtins).  */
int popcount32(uint32_t x)
{
	unsigned int count = 0;
	for (unsigned int i = 0; i < 32; i++)
	{
		if (READ_BIT(x, i))
		{
			count++;
		}
	}

    return count;
}

/* ---- Part D: in words, in this comment --------------------------------
 * TODO: In two sentences, explain what `volatile` tells the compiler and
 * why a pointer to a hardware register (e.g. a GPIO input) needs it.
 
 The keyword 'volatile' informs the compiler that the data stored at the 
 hardware register changes outside of normal code execution. This tells
 the compiler to disable caching and compiler optimizations on this variable,
 accessing and updating directly and right after usage.
 *
 */

/* ======================= tests (don't edit) ========================== */
static void test_single_bits(void)
{
    uint32_t r = 0;
    SET_BIT(r, 0);   assert(r == 0x00000001u);
    SET_BIT(r, 31);  assert(r == 0x80000001u);
    SET_BIT(r, 0);   assert(r == 0x80000001u);     /* setting twice is harmless */
    CLEAR_BIT(r, 0); assert(r == 0x80000000u);
    CLEAR_BIT(r, 5); assert(r == 0x80000000u);     /* clearing a 0 bit is harmless */
    TOGGLE_BIT(r, 4); assert(r == 0x80000010u);
    TOGGLE_BIT(r, 4); assert(r == 0x80000000u);
    assert(READ_BIT(r, 31) == 1u);
    assert(READ_BIT(r, 30) == 0u);
    uint32_t y = 0xFFFFFFFFu;
    CLEAR_BIT(y, 7); assert(y == 0xFFFFFF7Fu);
}

static void test_fields(void)
{
    assert(mask(0, 1) == 0x1u);
    assert(mask(4, 3) == 0x70u);
    assert(mask(8, 8) == 0xFF00u);
    assert(mask(0, 32) == 0xFFFFFFFFu);            /* watch out: 1u << 32 is undefined */

    uint32_t reg = 0xFFFFFFFFu;
    reg = set_field(reg, 4, 3, 0x5u);              /* bits 4..6 become 101 */
    assert(reg == 0xFFFFFFDFu);
    assert(get_field(reg, 4, 3) == 0x5u);

    reg = set_field(0, 8, 4, 0xAu);
    assert(reg == 0x00000A00u);
    assert(get_field(reg, 8, 4) == 0xAu);

    reg = set_field(0, 0, 2, 0xFu);                /* value too wide: only low 2 bits kept */
    assert(reg == 0x3u);
}

static void test_popcount(void)
{
    assert(popcount32(0) == 0);
    assert(popcount32(1) == 1);
    assert(popcount32(0xF0u) == 4);
    assert(popcount32(0xFFFFFFFFu) == 32);
    assert(popcount32(0x80000001u) == 2);
}

int main(void)
{
    test_single_bits();
    test_fields();
    test_popcount();
    printf("All bit tests passed.\n");
    return 0;
}

