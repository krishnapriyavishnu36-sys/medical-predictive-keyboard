
/*
 * File Name: read_model.cpp
 * Project: NGram Predictive Keyboard
 * Description: Loads the trained N-gram model from a JSON file
 *              and displays the total number of unigrams, bigrams,
 *              and trigrams available in the model.
 * Language: C++
 * Library: nlohmann/json
 */

#include <iostream>          // Provides console input and output.
#include <fstream>           // Provides file reading and writing.
#include "nlohmann/json.hpp" // Provides JSON parsing and handling.

using json = nlohmann::json; // Creates a short alias for the JSON library.


/*
 * Function Name: main()
 * Return Type: int
 * Description: Opens the trained N-gram model, loads its JSON data,
 *              and displays the total number of unigram, bigram,
 *              and trigram entries.
 * Parameters: None
 */
int main()
{
    json model;  // Creates a JSON object to store the trained N-gram model.

    // Opens the trained N-gram model JSON file.
    std::ifstream file("../models/ngram_model.json");

    // Checks whether the model file was opened successfully.
    if (!file.is_open())
    {
        std::cout << "Error: Could not open model file!" << std::endl;
        return 1;  // Exits the program if the file cannot be opened.
    }

    file >> model;  // Reads the JSON data from the file into the model object.

    std::cout << "Model loaded successfully!" << std::endl;

    std::cout << "Total unigrams: "
              << model["unigram"].size() << std::endl;

    std::cout << "Total bigram: "
              << model["bigram"].size() << std::endl;

    std::cout << "Total trigram: "
              << model["trigram"].size() << std::endl;

    file.close();  // Closes the model JSON file.

    return 0;  // Indicates successful program execution.
}