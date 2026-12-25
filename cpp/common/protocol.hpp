#pragma once
#include <cstdint>
#include <time.h>

// The 3 kinds of messages the exchange can send.
enum class MsgType : uint8_t { Add = 1, Cancel = 2, Trade = 3 };

// An order is either a Buy or a Sell.
enum class Side : uint8_t { Buy = 0, Sell = 1 };

// One packet = one MdMessage. "pack(1)" means: no hidden gaps between fields.
#pragma pack(push, 1)
struct MdMessage {
    uint64_t seq;        // packet number: 1, 2, 3... helps us notice lost packets
    uint64_t send_ts_ns; // the time (in nanoseconds) when it was sent
    uint64_t order_id;   // which order this message is about
    int64_t  price;      // price in ticks (10000 means 100.00)
    uint32_t qty;        // how many shares
    MsgType  type;       // Add, Cancel or Trade
    Side     side;       // Buy or Sell
};
#pragma pack(pop)

// Safety check: if the size is not 38 bytes, the compiler stops with an error.
static_assert(sizeof(MdMessage) == 38, "MdMessage must be 38 bytes");

// Returns the current time in nanoseconds (1 second = 1,000,000,000 ns).
// We use it to measure how long a packet takes.
inline uint64_t now_ns() {
    timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<uint64_t>(ts.tv_sec) * 1000000000ull + static_cast<uint64_t>(ts.tv_nsec);
}
