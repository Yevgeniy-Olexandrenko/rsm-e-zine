// hrust: Hrust 2 packer for HRiP archives.
//   hrip    - Hrust Library 2.03 port (hrust203.cpp), identical to HRiP
//   optimal - Optimal Hrust 2.1 by Eugene Larchenko (optimal/)

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

#include "hrust203.h"
#include "optimal/compress.h"

static const char* VERSION = "1.0";

static Compressor optimal;   // large static buffers

static void Usage()
{
    printf(
        "hrust %s - Hrust 2 packer for HRiP archives\n"
        "Hrust Library 2.03 (C) Dmitry Pyankov (Hrumer); Optimal Hrust (C) Eugene Larchenko\n"
        "\n"
        "Usage: hrust [options] <input> <output>\n"
        "\n"
        "  -m hrip|optimal  algorithm (default: hrip)\n"
        "                     hrip    - Hrust Library 2.03, as in the HRiP archiver\n"
        "                     optimal - Optimal Hrust 2.1, best compression\n"
        "  -f raw|block     output format (default: raw)\n"
        "                     raw   - Hrust 2 stream only (input as is if stored)\n"
        "                     block - \"Hrst2\" block with header and CRC16\n"
        "  -s N             hrip: speed FSPEED 1..255 (default: 255)\n"
        "  -g N             hrip: source-destination distance in bytes,\n"
        "                   0 = separate buffers (default: 0)\n"
        "  -q               quiet\n"
        "\n"
        "Input up to 65535 bytes. HRiP packs files in blocks of 16384 bytes.\n"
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

int main(int argc, char* argv[])
{
    const char* mode = "hrip";
    const char* format = "raw";
    Hrust203Options opt;
    bool quiet = false;
    const char* files[2];
    int nfiles = 0;

    for (int i = 1; i < argc; i++) {
        const char* a = argv[i];
        bool hasValue = i + 1 < argc;
        if (!strcmp(a, "-m") && hasValue) {
            mode = argv[++i];
        } else if (!strcmp(a, "-f") && hasValue) {
            format = argv[++i];
        } else if (!strcmp(a, "-s") && hasValue) {
            if (!ParseInt(argv[++i], 1, 255, &opt.speed)) {
                fprintf(stderr, "error: bad speed %s\n", argv[i]);
                return 2;
            }
        } else if (!strcmp(a, "-g") && hasValue) {
            if (!ParseInt(argv[++i], 0, 0xFFFF, &opt.gap)) {
                fprintf(stderr, "error: bad distance %s\n", argv[i]);
                return 2;
            }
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
    bool isHrip = !strcmp(mode, "hrip");
    bool isBlock = !strcmp(format, "block");
    if (nfiles != 2 || (!isHrip && strcmp(mode, "optimal")) || (!isBlock && strcmp(format, "raw"))) {
        Usage();
        return 2;
    }

    FILE* f = fopen(files[0], "rb");
    if (!f) {
        fprintf(stderr, "error: cannot open %s\n", files[0]);
        return 2;
    }
    std::vector<uint8_t> input(0x10000 + 1);
    size_t size = fread(input.data(), 1, input.size(), f);
    fclose(f);
    if (size > 0xFFFF) {
        fprintf(stderr, "error: input is longer than 65535 bytes\n");
        return 2;
    }
    input.resize(size);

    std::vector<uint8_t> packed;
    bool stored;
    if (isHrip) {
        if (opt.gap != 0 && opt.gap < 0x100) {
            fprintf(stderr, "error: distance must be 0 or at least 256\n");
            return 2;
        }
        opt.extra = isBlock ? 4 : 18;
        Hrust203Result r = Hrust203Pack(input.data(), (int)size, opt);
        packed.swap(r.data);
        stored = r.stored;
    } else {
        memcpy(optimal.Input, input.data(), size);
        optimal.InputSize = (int)size;
        optimal.CompressAuto();
        stored = optimal.Stored;
        packed.assign(optimal.Output + 8, optimal.Output + optimal.OutputSize);  // skip "hr21" header
    }

    std::vector<uint8_t> out;
    if (isBlock) {
        // DOPINFO = 4: CRC16 of packed and of source data
        unsigned crcSrc = Crc16(input.data(), size);
        unsigned crcPack = stored ? crcSrc : Crc16(packed.data(), packed.size());
        const uint8_t hdr[] = {
            'H', 'r', 's', 't', '2',
            (uint8_t)(stored ? 0x07 : 0x06),        // last block, end of archive
            (uint8_t)size, (uint8_t)(size >> 8),
            (uint8_t)packed.size(), (uint8_t)(packed.size() >> 8),
            4,
            (uint8_t)crcPack, (uint8_t)(crcPack >> 8),
            (uint8_t)crcSrc, (uint8_t)(crcSrc >> 8),
        };
        out.assign(hdr, hdr + sizeof(hdr));
    }
    out.insert(out.end(), packed.begin(), packed.end());

    f = fopen(files[1], "wb");
    if (!f || fwrite(out.data(), 1, out.size(), f) != out.size()) {
        fprintf(stderr, "error: cannot write %s\n", files[1]);
        if (f)
            fclose(f);
        remove(files[1]);
        return 2;
    }
    fclose(f);

    if (!quiet)
        printf("%s: %zu -> %zu%s\n", files[0], size, packed.size(), stored ? " (stored)" : "");
    return 0;
}
