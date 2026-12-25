#pragma once
#include <algorithm>
#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <unordered_map>
#include <utility>

#include "common/protocol.hpp"

class OrderBook {
public:
    // Apply one message to the book. Returns false if the order is unknown
    // (this can happen if packets were lost).
    bool on_message(const MdMessage& m) {
        switch (m.type) {
        case MsgType::Add:
            orders_[m.order_id] = Order{m.side, m.price, m.qty};
            add_to_level(m.side, m.price, m.qty);
            return true;
        case MsgType::Cancel: {
            auto it = orders_.find(m.order_id);
            if (it == orders_.end()) return false;
            reduce_level(it->second.side, it->second.price, it->second.qty);
            orders_.erase(it);
            return true;
        }
        case MsgType::Trade: {
            auto it = orders_.find(m.order_id);
            if (it == orders_.end()) return false;
            uint32_t fill = std::min(m.qty, it->second.qty);
            reduce_level(it->second.side, it->second.price, fill);
            it->second.qty -= fill;
            if (it->second.qty == 0) orders_.erase(it);
            return true;
        }
        }
        return false;
    }

    using Top = std::optional<std::pair<int64_t, uint64_t>>;  // (price, total quantity there)
    Top best_bid() const { return bids_.empty() ? Top{} : Top{*bids_.begin()}; }
    Top best_ask() const { return asks_.empty() ? Top{} : Top{*asks_.begin()}; }
    size_t open_orders() const { return orders_.size(); }

private:
    struct Order { Side side; int64_t price; uint32_t qty; };

    std::unordered_map<uint64_t, Order> orders_;
    std::map<int64_t, uint64_t, std::greater<int64_t>> bids_;  // price -> total quantity
    std::map<int64_t, uint64_t>                        asks_;

    void add_to_level(Side s, int64_t price, uint64_t q) {
        if (s == Side::Buy) bids_[price] += q; else asks_[price] += q;
    }
    void reduce_level(Side s, int64_t price, uint64_t q) {
        if (s == Side::Buy) reduce(bids_, price, q); else reduce(asks_, price, q);
    }
    template <typename M>
    static void reduce(M& m, int64_t price, uint64_t q) {
        auto it = m.find(price);
        if (it == m.end()) return;
        if (it->second <= q) m.erase(it); else it->second -= q;
    }
};