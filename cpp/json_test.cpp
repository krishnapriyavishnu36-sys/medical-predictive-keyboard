
/*
 * File Name: json_test.cpp
 * Project: NGram Predictive Keyboard
 * Description: Demonstrates creating, storing, and displaying JSON data
 *              using the nlohmann/json library.
 * Language: C++
 * Library: nlohmann/json
 */

// Include the input/output library for displaying console output.
#include <iostream>

// Include the nlohmann JSON library for handling JSON data.
#include "nlohmann/json.hpp"

// Create a short alias for nlohmann::json.
using json = nlohmann::json;

/*
 * Function Name: main()
 * Return Type: int
 * Description: Creates a JSON object, stores project information,
 *              and displays the formatted JSON output.
 * Parameters: None
 */
int main()
{
    // Create an empty JSON object.
    json test_data;

    // Store the project name in the JSON object.
    test_data["project"] = "NGram Predictive Keyboard";

    // Store the programming language in the JSON object.
    test_data["language"] = "C++";

    // Store the JSON library name in the JSON object.
    test_data["library"] = "nlohmann/json";

    // Display the JSON data with four-space indentation.
    std::cout << test_data.dump(4) << std::endl;

    // Return 0 to indicate successful program execution.
    return 0;
}