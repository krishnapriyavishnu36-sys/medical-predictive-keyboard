
#include <iostream>
#include <fstream>
#include "nlohmann/json.hpp"

using json = nlohmann::json;

int main()
{
    json model;

    std::ifstream file("../models/ngram_model.json");

    if (!file.is_open())
    {
        std::cout << "Error: Could not open model file!" << std::endl;
        return 1;
    }

    file >> model;

    std::cout << "Model loaded successfully!" << std::endl;

    std::cout << "Total unigrams: "
              << model["unigram"].size() << std::endl;

    std::cout << "Total bigrams: "
              << model["bigram"].size() << std::endl;

    std::cout << "Total trigrams: "
              << model["trigram"].size() << std::endl;

    file.close();

    return 0;
}