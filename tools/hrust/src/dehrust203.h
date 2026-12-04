// Port of the Hrust Library 2.03 depacker (procedure DEHRUST, docs/dehr23.txt).

#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

// Unpacks a Hrust 2 stream (what follows the "Hrst2" block header).
// On success appends the data to `out`, sets `used` to the stream length
// and returns nullptr; otherwise returns an error message.
const char* Dehrust203(const uint8_t* src, size_t size, std::vector<uint8_t>& out, size_t* used);
