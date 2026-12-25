#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "feed_handler/order_book.hpp"
namespace py = pybind11;

PYBIND11_MODULE(orderbook, m) {
    py::class_<OrderBook>(m, "OrderBook")
        .def(py::init<>())
        .def("apply", [](OrderBook& b, int type, int side, uint64_t id, int64_t price, uint32_t qty) {
            MdMessage x{};
            x.type = static_cast<MsgType>(type);
            x.side = static_cast<Side>(side);
            x.order_id = id; x.price = price; x.qty = qty;
            return b.on_message(x);
        })
        .def("best_bid", &OrderBook::best_bid)
        .def("best_ask", &OrderBook::best_ask);
}