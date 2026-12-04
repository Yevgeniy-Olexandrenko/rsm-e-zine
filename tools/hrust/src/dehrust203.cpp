// Port of DEHRUST (Hrust Library 2.03); labels refer to docs/dehr23.txt.
// Registers keep their Z80 names: C is the flag byte, B a counter, A the
// accumulator; the copy length and offset (BC', HL') are `count` / `offset`.

#include "dehrust203.h"

namespace {

const char* const TRUNCATED = "packed data is truncated";

class Reader
{
public:
    Reader(const uint8_t* src, size_t size) : src_(src), size_(size) {}

    bool ok = true;
    size_t pos = 0;

    int Byte()
    {
        if (pos >= size_) {
            ok = false;
            return 0;
        }
        return src_[pos++];
    }

    // SLA C : JR NZ,$+6 : LD C,(HL) : INC HL : RL C
    int Bit()
    {
        int carry = c_ >> 7;
        c_ = (c_ << 1) & 0xFF;
        if (c_ == 0) {
            int b = Byte();
            carry = b >> 7;
            c_ = (b << 1 | 1) & 0xFF;
        }
        return carry;
    }

    // RLA until a 1 leaves A (DPC2, DPC10)
    int BitsUntilCarry(int a)
    {
        for (;;) {
            int carry = a >> 7;
            a = (a << 1 | Bit()) & 0xFF;
            if (carry)
                return a;
        }
    }

private:
    const uint8_t* src_;
    size_t size_;
    int c_ = 0x80;
};

} // namespace

const char* Dehrust203(const uint8_t* src, size_t size, std::vector<uint8_t>& out, size_t* used)
{
    const size_t MAXOUT = 0xFFFF;
    if (size < 7)
        return TRUNCATED;
    const size_t base = out.size();
    Reader in(src, size);
    in.pos = 6;                                  // the last 6 bytes of the result

    int a, b, count = 0, offset;

dpc1:
    out.push_back((uint8_t)in.Byte());
dpc0a:
    if (!in.ok)
        return TRUNCATED;
    if (out.size() - base > MAXOUT)
        return "unpacked data longer than 65535 bytes";
    if (in.Bit())
        goto dpc1;

    b = 1;
    for (;;) {                                   // DPC4
        a = in.BitsUntilCarry(0x40);             // 2 bits
        if (a < 3) {
            a += b;
            break;
        }
        b += 3;
        if (b == 0x10) {
            a = b;
            break;
        }
    }
    // DPC3
    if (a == 4)
        goto dpc5;
    if (a > 4)
        a--;                                     // ADC A,#FF
dpc8a:
    count = (count & 0xFF00) | a;                // DPC8: C' = A, H' = #FF
    offset = 0xFF00;
    if (a == 1) {                                // DPC9: offset -8..-1
        offset |= in.BitsUntilCarry(0x3F);
        goto dpc11;
    }
    if (a == 2)
        goto dpc12;
dpc8z:
    if (in.Bit())
        goto dpc12;
    {
        b = in.BitsUntilCarry(0x7F);             // 2 bits, B = #FC..#FF
        a = 0xFF;
        do {                                     // DPC9B: high byte of the offset
            a = ((a << 1 | in.Bit()) - 1) & 0xFF;
            b = (b + 1) & 0xFF;
        } while (b != 0);
        if (a == 0xFF - 30)
            a = in.Byte();
        offset = a << 8;
    }
dpc12:
    offset = (offset & 0xFF00) | in.Byte();
dpc11:
    if (!in.ok)
        return TRUNCATED;
    {
        size_t dist = 0x10000 - offset;
        if (dist > out.size() - base)
            return "offset points before the start of data";
        for (int i = 0; i < count; i++)
            out.push_back(out[out.size() - dist]);
        count = 0;
    }
    goto dpc0a;

dpc5:                                            // length code 4
    if (!in.Bit()) {                             // DPC5A1: literal run
        int n = in.BitsUntilCarry(0x10);         // 4 bits
        for (int i = (n + 6) * 2; i > 0; i--)
            out.push_back((uint8_t)in.Byte());
        goto dpc0a;
    }
    a = in.Byte();
    if (a >= 0x10)
        goto dpc8a;
    if (a == 0)
        goto dpc6;
    count = a << 8;                              // B' = A
    a = in.Byte();
    count |= a;                                  // JR DPC8 skips CP 2
    offset = 0xFF00;
    goto dpc8z;

dpc6:                                            // end of stream
    if (!in.ok)
        return TRUNCATED;
    out.insert(out.end(), src, src + 6);
    if (out.size() - base > MAXOUT)
        return "unpacked data longer than 65535 bytes";
    *used = in.pos;
    return nullptr;
}
