#include <iostream>
#include "nlohmann/json.hpp"

using json = nlohmann::json;

int main()
{
    json test_data;

    test_data["project"] = "NGram Predictive Keyboard";
    test_data["language"] = "C++";
    test_data["library"] = "nlohmann/json";

    std::cout << test_data.dump(4) << std::endl;

    return 0;
}
