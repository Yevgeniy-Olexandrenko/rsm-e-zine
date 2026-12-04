// Exact port of the Hrust Library 2.03 packer (Dmitry Pyankov aka Hrumer), used by
// the HRiP archiver. Z80 source: docs/hrust23.txt, procedure HRUST.
// Output: the Hrust 2 stream that follows the "Hrst2" block header.

#pragma once

#include <cstdint>
#include <vector>

struct Hrust203Options
{
    // FSPEED 1..255, 255 = best (library default).
    int speed = 255;

    // Source-destination distance (HL - DE on entry to HRUST). The search does
    // not go below the output pointer. 0 = separate buffers, no limit.
    int gap = 0;

    // DOPINFO; only shifts the output pointer when gap != 0.
    int extra = 18;
};

struct Hrust203Result
{
    std::vector<uint8_t> data; // packed stream, or the input itself when stored
    bool stored = false;
};

Hrust203Result Hrust203Pack(const uint8_t* input, int size, const Hrust203Options& opt);
