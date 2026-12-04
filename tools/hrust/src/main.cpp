// hrust: Hrust 2 packer and depacker for HRiP archives, a port of
// Hrust Library 2.03 by Dmitry Pyankov (Hrumer).

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "dehrust203.h"
#include "hrust203.h"

static const char* VERSION = "1.1";

static void Usage()
{
    printf(
        "hrust %s - Hrust 2 packer/depacker for HRiP archives\n"
        "Port of Hrust Library 2.03 (C) Dmitry Pyankov (Hrumer)\n"
        "\n"
        "Usage: hrust [options] <input> <output>\n"
        "\n"
        "  -d               unpack (default: pack)\n"
        "  -f raw|block     format of the packed data (default: raw)\n"
        "                     raw   - Hrust 2 stream only (input as is if stored)\n"
        "                     block - \"Hrst2\" blocks with header and CRC16\n"
        "  -s N             pack: speed FSPEED 1..255 (default: 255)\n"
        "  -g N             pack: source-destination distance in bytes,\n"
        "                   0 = separate buffers (default: 0)\n"
        "  -q               quiet\n"
        "\n"
        "Data up to 65535 bytes. HRiP packs files in blocks of 16384 bytes.\n"
        "Unpacking blocks reads them up to the one marked last and checks CRC16.\n"
        "Exit code: 0 = OK, 2 = error.\n",
        VERSION);
}

// CRC16 as in CRC16F2 / CRCCALC: polynomial #1021, initial value 0, MSB first.
static unsigned Crc16(const uint8_t* p, size_t n)
{
    unsigned crc = 0;
    while (n--) {
        crc ^= (unsigned)*p++ << 8;
        for (int i = 0; i < 8; i++)
            crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) & 0xFFFF : (crc << 1) & 0xFFFF;
    }
    return crc;
}

static bool ParseInt(const char* s, int lo, int hi, int* out)
{
    char* end;
    long v = strtol(s, &end, 0);
    if (*s == 0 || *end != 0 || v < lo || v > hi)
        return false;
    *out = (int)v;
    return true;
}

static int Fail(const std::string& msg)
{
    fprintf(stderr, "error: %s\n", msg.c_str());
    return 2;
}

static void PutWord(std::vector<uint8_t>& v, unsigned w)
{
    v.push_back((uint8_t)w);
    v.push_back((uint8_t)(w >> 8));
}

static unsigned Word(const uint8_t* p) { return p[0] | p[1] << 8; }

static std::string Pack(const std::vector<uint8_t>& input, bool block, Hrust203Options opt,
                        std::vector<uint8_t>& out, bool* stored)
{
    if (input.size() > 0xFFFF)
        return "input is longer than 65535 bytes";
    if (opt.gap != 0 && opt.gap < 0x100)
        return "distance must be 0 or at least 256";
    opt.extra = block ? 4 : 18;
    Hrust203Result r = Hrust203Pack(input.data(), (int)input.size(), opt);
    *stored = r.stored;
    if (block) {
        // DOPINFO = 4: CRC16 of packed and of source data
        unsigned crcSrc = Crc16(input.data(), input.size());
        unsigned crcPack = r.stored ? crcSrc : Crc16(r.data.data(), r.data.size());
        out.assign({'H', 'r', 's', 't', '2', (uint8_t)(r.stored ? 0x07 : 0x06)});  // last block, end of archive
        PutWord(out, (unsigned)input.size());
        PutWord(out, (unsigned)r.data.size());
        out.push_back(4);
        PutWord(out, crcPack);
        PutWord(out, crcSrc);
    }
    out.insert(out.end(), r.data.begin(), r.data.end());
    return "";
}

static std::string UnpackRaw(const std::vector<uint8_t>& input, std::vector<uint8_t>& out)
{
    size_t used;
    if (const char* err = Dehrust203(input.data(), input.size(), out, &used))
        return err;
    if (used != input.size())
        return "data after the end of the stream";
    return "";
}

// Unpacks "Hrst2" blocks up to the one with the "last block" flag.
static std::string UnpackBlocks(const std::vector<uint8_t>& input, std::vector<uint8_t>& out)
{
    size_t pos = 0;
    for (int n = 0;; n++) {
        std::string where = "block " + std::to_string(n) + ": ";
        const uint8_t* h = input.data() + pos;
        if (input.size() - pos < 11 || memcmp(h, "Hrst2", 5) != 0)
            return where + "no \"Hrst2\" header";
        int flags = h[5];
        size_t unpacked = Word(h + 6), packed = Word(h + 8), extra = h[10];
        if (flags & 0x80)
            return where + "directory entries are not supported";
        if (input.size() - pos < 11 + extra + packed)
            return where + "block is truncated";
        const uint8_t* data = h + 11 + extra;
        size_t start = out.size();
        if (flags & 0x01) {
            if (packed != unpacked)
                return where + "stored block with different lengths";
            out.insert(out.end(), data, data + packed);
        } else {
            size_t used;
            if (const char* err = Dehrust203(data, packed, out, &used))
                return where + err;
            if (used != packed)
                return where + "packed length does not match the stream";
            if (out.size() - start != unpacked)
                return where + "unpacked length does not match the header";
        }
        if (extra >= 2 && Word(h + 11) != Crc16(data, packed))
            return where + "CRC16 of packed data does not match";
        if (extra >= 4 && Word(h + 13) != Crc16(out.data() + start, unpacked))
            return where + "CRC16 of unpacked data does not match";
        pos += 11 + extra + packed;
        if (flags & 0x02)
            break;
        if (pos == input.size())
            return where + "no block marked last";
    }
    if (pos != input.size())
        return "data after the last block";
    return "";
}

int main(int argc, char* argv[])
{
    bool unpack = false, block = false, quiet = false;
    Hrust203Options opt;
    const char* files[2];
    int nfiles = 0;

    for (int i = 1; i < argc; i++) {
        const char* a = argv[i];
        bool hasValue = i + 1 < argc;
        if (!strcmp(a, "-d")) {
            unpack = true;
        } else if (!strcmp(a, "-f") && hasValue) {
            const char* f = argv[++i];
            if (!strcmp(f, "block"))
                block = true;
            else if (strcmp(f, "raw"))
                return Fail(std::string("bad format ") + f);
        } else if (!strcmp(a, "-s") && hasValue) {
            if (!ParseInt(argv[++i], 1, 255, &opt.speed))
                return Fail(std::string("bad speed ") + argv[i]);
        } else if (!strcmp(a, "-g") && hasValue) {
            if (!ParseInt(argv[++i], 0, 0xFFFF, &opt.gap))
                return Fail(std::string("bad distance ") + argv[i]);
        } else if (!strcmp(a, "-q")) {
            quiet = true;
        } else if (a[0] == '-' && a[1] != 0) {
            Usage();
            return 2;
        } else if (nfiles < 2) {
            files[nfiles++] = a;
        } else {
            Usage();
            return 2;
        }
    }
    if (nfiles != 2) {
        Usage();
        return 2;
    }

    FILE* f = fopen(files[0], "rb");
    if (!f)
        return Fail(std::string("cannot open ") + files[0]);
    std::vector<uint8_t> input;
    static uint8_t buf[0x10000];
    size_t n;
    while ((n = fread(buf, 1, sizeof(buf), f)) > 0)
        input.insert(input.end(), buf, buf + n);
    fclose(f);

    std::vector<uint8_t> out;
    bool stored = false;
    std::string err = unpack ? (block ? UnpackBlocks(input, out) : UnpackRaw(input, out))
                             : Pack(input, block, opt, out, &stored);
    if (!err.empty())
        return Fail(std::string(files[0]) + ": " + err);

    f = fopen(files[1], "wb");
    if (!f || fwrite(out.data(), 1, out.size(), f) != out.size()) {
        if (f)
            fclose(f);
        remove(files[1]);
        return Fail(std::string("cannot write ") + files[1]);
    }
    fclose(f);

    if (!quiet)
        printf("%s: %zu -> %zu%s\n", files[0], input.size(), out.size(), stored ? " (stored)" : "");
    return 0;
}
