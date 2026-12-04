// Port of the Hrust Library 2.03 packer; labels refer to docs/hrust23.txt.
// The Z80 code keys its tables by absolute address and bounds the search by
// the output pointer, so the port emulates the same memory layout.

#include "hrust203.h"

#include <cstring>

namespace {

const int OKNO = 0x4000;    // search window
const int MAXNOT = 42;      // longest literal run
const int MAXLEN = 0x0FFF;  // longest match
const int BASE_HEADER = 11; // "Hrst2" + flags + 2 lengths + DOPINFO

int Hi(int v) { return (v & 0xFFFF) >> 8; }

class Packer
{
public:
    Packer(const uint8_t* input, int size, const Hrust203Options& opt)
        : size_(size), speed_(opt.speed), overlay_(opt.gap != 0)
    {
        from_ = 0x10000;
        to_ = overlay_ ? from_ - opt.gap : from_ + size + 0x100;
        mem_.assign(to_ + 3 * size + 0x10000, 0);
        memcpy(&mem_[from_], input, size);
        header_ = BASE_HEADER + opt.extra;
    }

    Hrust203Result Run();

private:
    std::vector<uint8_t> mem_;
    int size_, speed_;
    bool overlay_;
    int from_, to_, header_;
    int topack2_, lstbyte_, nachadr_;

    // TABL1: last position by byte pair, TABL2: chain links by address
    std::vector<int> t1_ = std::vector<int>(0x2000);
    std::vector<int> t2_ = std::vector<int>(0x4000);

    // state, names from the source
    int tekadr_ = 0, maxposl_ = MAXLEN, notkol_ = 0, adrnot_ = 0;
    int kolodin_ = 0, bigkol_ = 0, smesh_ = 0, nextadr_ = 0;
    int oldsp21_ = 0, tosp_ = 0;
    bool checkOn_ = true;

    // bit output: PUTBITB = next free byte, PUTBITA = current flag byte
    int putbitb_ = 0, putbita_ = 0, putbitc_ = 1;

    int Pb(int bit);
    void PutByte(int b) { mem_[putbitb_++] = (uint8_t)b; }
    void Bits(int value, int count) { while (count--) Pb(value >> count); }

    static int Key(int b0, int b1) { return b0 | (b1 & 0x1F) << 8; }
    void Insert(int pos);

    void Poisk();
    void FillPoi();
    void PutNot();
    void PutNotT() { if (notkol_) PutNot(); }
    int Put();
    bool Check();
};

// PB: one flag bit, MSB first; the flag byte is reserved at its first bit.
// Returns 1 when the flag byte is complete.
int Packer::Pb(int bit)
{
    bit &= 1;
    if (putbitc_ == 1) {
        putbitc_ = 2 | bit;
        putbita_ = putbitb_++;
        return 0;
    }
    putbitc_ = putbitc_ << 1 | bit;
    if (putbitc_ & 0x100) {
        mem_[putbita_] = (uint8_t)putbitc_;
        putbitc_ = 1;
        return 1;
    }
    return 0;
}

// Adds the pair at pos to the hash chain.
void Packer::Insert(int pos)
{
    int key = Key(mem_[pos], mem_[pos + 1]);
    int old = t1_[key];
    t1_[key] = pos + 1;
    t2_[(pos + 1) & 0x3FFF] = old;
}

// POISK: finds a match at TEKADR. Result: KOLODIN (0 = none, 1, 2..254,
// 255 = long, length in BIGKOL), SMESH (negative offset), NEXTADR.
void Packer::Poisk()
{
    bool jump1 = false;   // a pair has already been seen (JUMP1 = POISK72)
    bool skach2 = false;  // only 2 bytes left (SKACH2 = KONETS)
    int maxpsl = maxposl_ - 2;
    kolodin_ = 0;
    bigkol_ = 0xFF;

    if (maxposl_ == 1)
        goto konets;      // nothing to search, tables are not updated
    if (maxposl_ == 2)
        skach2 = true;

    {
        // lower bound of the window: OKNO back, but not below the output
        int ix = tekadr_ - OKNO + 1;
        if (overlay_ && ix < putbitb_)
            ix = putbitb_;

        int key = Key(mem_[tekadr_], mem_[tekadr_ + 1]);
        tosp_ = t1_[key];
        t1_[key] = tekadr_ + 1;
        oldsp21_ = tekadr_ + 1;
        nextadr_ = tekadr_ + 1;
        int b1 = mem_[tekadr_ + 1];

        // table values are "address of the pair + 1"
        int hl = tosp_;
        int de = tekadr_ + 2;
        for (;;) {
            if (hl < ix)                          // POISK52
                goto konets;
            if (mem_[hl] != b1) {                 // POISK5 -> POISK61
                hl = t2_[hl & 0x3FFF];
                continue;
            }
            hl++;
            if (!jump1) {                         // FROMJ: only the nearest pair
                int d = hl - de;
                if (d >= -256) {
                    kolodin_ = 2;
                    smesh_ = d;
                    nextadr_ = de;
                }
                jump1 = true;
            }
            if (skach2)
                goto konets;
            if (mem_[de] != mem_[hl]) {           // POISK72 -> POISK7
                hl = t2_[(hl - 1) & 0x3FFF];
                continue;
            }

            int adrfile = hl;                     // POISK71
            int bc = maxpsl;
            for (;;) {
                bool eq = mem_[de] == mem_[hl];
                hl++; de++; bc--;
                if (!eq) { hl--; de--; bc++; break; }
                if (bc == 0) break;
            }
            int len = maxposl_ - bc;
            int d = hl - de;
            if (len >= 256) {                     // PSK1: take it and stop
                bigkol_ = len;
                kolodin_ = 0xFF;
                smesh_ = d;
                nextadr_ = de;
                goto konets;
            }
            bool take = true;
            if (len - 1 < kolodin_)
                take = false;
            // one byte longer is not worth a far offset (4-bit -> 8-bit high part)
            else if (len - 1 == kolodin_ && Hi(smesh_) >= 0xFF - 30 + 1 && Hi(d) < 0xFF - 30 + 1)
                take = false;
            // length 3 only with a short offset
            else if (len < 4 && Hi(d) < 0xFF - 29 + 1)
                take = false;
            if (take) {                           // PSK1A
                kolodin_ = len;
                smesh_ = d;
                nextadr_ = de;
            }
            de = tekadr_ + 2;                     // POISK8
            hl = t2_[(adrfile - 1) & 0x3FFF];
        }
    }

konets:
    t2_[oldsp21_ & 0x3FFF] = tosp_;
    if (kolodin_ || notkol_ >= 12)
        return;
    // single byte up to 8 back (CPDR)
    for (int p = tekadr_ - 1; p >= tekadr_ - 8; p--) {
        if (mem_[p] == mem_[tekadr_]) {
            if (p >= nachadr_) {
                kolodin_ = 1;
                smesh_ = p - tekadr_;
            }
            return;
        }
    }
}

// FILLPOI: inserts the positions inside the match just emitted.
void Packer::FillPoi()
{
    if (kolodin_ >= speed_)
        return;
    for (int i = 1; i < kolodin_; i++)
        Insert(tekadr_ + i);
}

// PUTNOT: flushes the pending literals.
void Packer::PutNot()
{
    int count = notkol_, src = adrnot_;
    notkol_ = 0;
    if (count < 12) {
        while (count--) {
            Pb(1);
            PutByte(mem_[src++]);
        }
        return;
    }
    Bits(0x18, 6);                     // 011000
    int c = count - 12;
    Bits(c >> 1, 4);
    for (int i = 0; i < (count & ~1); i++)
        PutByte(mem_[src++]);
    if (c & 1) {                       // odd run: last byte as a single literal
        Pb(1);
        PutByte(mem_[src]);
    }
}

// PUT / NACH3: emits the result of POISK, returns the next position.
int Packer::Put()
{
    if (kolodin_ == 0) {               // NOTCOMP
        if (notkol_ == 0)
            adrnot_ = tekadr_;
        if (++notkol_ == MAXNOT)
            PutNot();
        return tekadr_ + 1;
    }
    PutNotT();
    if (kolodin_ == 1) {
        Bits(0, 3);
        Bits(smesh_, 3);
        return tekadr_ + 1;
    }
    if (kolodin_ == 2) {
        Bits(1, 3);
        PutByte(smesh_);
        FillPoi();
        return nextadr_;
    }

    if (kolodin_ == 3) {
        Bits(2, 3);
    } else if (kolodin_ < 15) {
        Pb(0);
        int a = kolodin_ - 3;
        do { Pb(1); Pb(1); a -= 3; } while (a >= 0);
        Bits(a + 3, 2);
    } else if (kolodin_ == 15) {
        Pb(0);
        Bits(0x3FF, 10);
    } else {
        Bits(0x19, 6);                 // 011001
        if (kolodin_ != 0xFF) {
            PutByte(kolodin_);
        } else {
            if (bigkol_ >> 8)
                PutByte(bigkol_ >> 8);
            PutByte(bigkol_);
        }
    }

    // offset (TRI1)
    int h = Hi(smesh_), l = smesh_ & 0xFF;
    if (h == 0xFF) {
        Pb(1);
    } else {
        Pb(0);
        if (h >= 0xFF - 2)       { Pb(1); Pb(1); Pb(h + 1); }
        else if (h >= 0xFF - 6)  { Pb(1); Pb(0); Bits(h + 3, 2); }
        else if (h >= 0xFF - 14) { Pb(0); Pb(1); Bits(h + 7, 3); }
        else if (h >= 0xFF - 28) { Pb(0); Pb(0); Bits(h + 15, 4); }   // -30 is not used here
        else                     { Bits(0, 6); PutByte(h); }
    }
    PutByte(l);
    FillPoi();
    return nextadr_;
}

// CHECK: once the output comes within 64 bytes of the source, decides
// whether to store the block (CHKPOIN = 0, CHECK_S is off).
bool Packer::Check()
{
    if (!overlay_ || !checkOn_)
        return false;
    if (from_ - 64 >= putbitb_)
        return false;
    checkOn_ = false;
    // as in CHECKS: unsigned 16-bit compare, operands look swapped
    int stalo = (topack2_ - putbitb_ - 6) & 0xFFFF;
    int bilo = tekadr_ - from_;
    return bilo < stalo;
}

Hrust203Result Packer::Run()
{
    Hrust203Result res;
    tekadr_ = nachadr_ = from_;
    topack2_ = to_ + header_;
    lstbyte_ = from_ + size_ - 6;
    memmove(&mem_[topack2_], &mem_[lstbyte_], 6);   // last 6 bytes go first
    putbitb_ = topack2_ + 6;

    Poisk();                         // only fills the tables
    PutByte(mem_[tekadr_++]);        // first byte as is

    bool stored = false;
    for (;;) {                       // CRUN2 / CRUN1
        int rem = lstbyte_ - tekadr_;
        if (rem == 0)
            break;
        if (rem < 0x1000)
            maxposl_ = rem;
        Poisk();
        tekadr_ = Put();
        if (Check()) {
            stored = true;
            break;
        }
    }

    if (!stored) {                   // CRUNEND
        PutNotT();
        int done = 0;
        for (int i = 5; i >= 0; i--)
            done = Pb(0x19 >> i);    // end marker 011001 + byte #00
        PutByte(0);
        while (!done)
            done = Pb(0);
        // CHECK2
        bool overrun = overlay_ && putbitb_ >= from_;
        if (!overrun && putbitb_ - topack2_ > size_ - 1)
            stored = true;
    }

    if (stored) {
        res.stored = true;
        res.data.assign(mem_.begin() + from_, mem_.begin() + from_ + size_);
    } else {
        res.data.assign(mem_.begin() + topack2_, mem_.begin() + putbitb_);
    }
    return res;
}

} // namespace

Hrust203Result Hrust203Pack(const uint8_t* input, int size, const Hrust203Options& opt)
{
    if (size < 8) {
        // "Files shorter than 8 bytes cannot be packed" (hrustnfo)
        Hrust203Result res;
        res.stored = true;
        res.data.assign(input, input + size);
        return res;
    }
    Packer packer(input, size, opt);
    return packer.Run();
}
