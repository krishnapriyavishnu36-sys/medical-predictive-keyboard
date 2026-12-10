
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <sstream>
#include <algorithm>
#include <cctype>
#define NOMINMAX
#include <windows.h>

#include "nlohmann/json.hpp"

using json = nlohmann::json;

// Python executable and script paths
const std::string PYTHON_PATH =
    "C:\\Users\\krish\\OneDrive\\Desktop\\NGram-Predictive-Keyboard\\.venv\\Scripts\\python.exe";

const std::string PYTHON_SCRIPT =
    "C:\\Users\\krish\\OneDrive\\Desktop\\NGram-Predictive-Keyboard\\python\\spell_service.py";


class PythonService
{
private:
    HANDLE python_input = nullptr;
    HANDLE python_output = nullptr;
    PROCESS_INFORMATION process_info{};

public:

    bool start()
    {
        SECURITY_ATTRIBUTES security_attributes{};
        security_attributes.nLength = sizeof(SECURITY_ATTRIBUTES);
        security_attributes.bInheritHandle = TRUE;

        HANDLE child_stdin_read = nullptr;
        HANDLE child_stdin_write = nullptr;
        HANDLE child_stdout_read = nullptr;
        HANDLE child_stdout_write = nullptr;

        if (!CreatePipe(
            &child_stdin_read,
            &child_stdin_write,
            &security_attributes,
            0))
        {
            return false;
        }

        if (!CreatePipe(
            &child_stdout_read,
            &child_stdout_write,
            &security_attributes,
            0))
        {
            CloseHandle(child_stdin_read);
            CloseHandle(child_stdin_write);
            return false;
        }

        SetHandleInformation(
            child_stdin_write,
            HANDLE_FLAG_INHERIT,
            0
        );

        SetHandleInformation(
            child_stdout_read,
            HANDLE_FLAG_INHERIT,
            0
        );

        STARTUPINFOA startup_info{};
        startup_info.cb = sizeof(STARTUPINFOA);
        startup_info.dwFlags = STARTF_USESTDHANDLES;
        startup_info.hStdInput = child_stdin_read;
        startup_info.hStdOutput = child_stdout_write;
        startup_info.hStdError = GetStdHandle(STD_ERROR_HANDLE);

        std::string command =
            "\"" + PYTHON_PATH + "\" \"" + PYTHON_SCRIPT + "\"";

        std::vector<char> command_buffer(
            command.begin(),
            command.end()
        );

        command_buffer.push_back('\0');

        BOOL success = CreateProcessA(
            nullptr,
            command_buffer.data(),
            nullptr,
            nullptr,
            TRUE,
            CREATE_NO_WINDOW,
            nullptr,
            nullptr,
            &startup_info,
            &process_info
        );

        CloseHandle(child_stdin_read);
        CloseHandle(child_stdout_write);

        if (!success)
        {
            CloseHandle(child_stdin_write);
            CloseHandle(child_stdout_read);
            return false;
        }

        python_input = child_stdin_write;
        python_output = child_stdout_read;

        return true;
    }


    std::string correct(const std::string& input_text)
    {
        if (python_input == nullptr ||
            python_output == nullptr)
        {
            return input_text;
        }

        std::string message = input_text + "\n";

        DWORD bytes_written = 0;

        BOOL write_success = WriteFile(
            python_input,
            message.c_str(),
            static_cast<DWORD>(message.size()),
            &bytes_written,
            nullptr
        );

        if (!write_success)
        {
            return input_text;
        }

        std::string result;
        char ch;
        DWORD bytes_read = 0;

        while (true)
        {
            BOOL read_success = ReadFile(
                python_output,
                &ch,
                1,
                &bytes_read,
                nullptr
            );

            if (!read_success || bytes_read == 0)
            {
                return input_text;
            }

            if (ch == '\n')
            {
                break;
            }

            if (ch != '\r')
            {
                result += ch;
            }
        }

        return result;
    }


    void stop()
    {
        if (python_input != nullptr)
        {
            CloseHandle(python_input);
            python_input = nullptr;
        }

        if (python_output != nullptr)
        {
            CloseHandle(python_output);
            python_output = nullptr;
        }

        if (process_info.hProcess != nullptr)
        {
            WaitForSingleObject(process_info.hProcess, 5000);

            DWORD exit_code = 0;

            if (GetExitCodeProcess(process_info.hProcess, &exit_code)
                && exit_code == STILL_ACTIVE)
            {
                TerminateProcess(process_info.hProcess, 1);
            }

            CloseHandle(process_info.hProcess);
            CloseHandle(process_info.hThread);

            process_info = {};
        }
    }

    ~PythonService()
    {
        stop();
    }
};


int main()
{
    // Step 1: Load the trained N-gram model

    json model;

    std::ifstream file("../models/ngram_model.json");

    if (!file.is_open())
    {
        std::cout << "Error: Could not open model file!"
                  << std::endl;
        return 1;
    }

    file >> model;
    file.close();

    std::cout << "N-gram model loaded successfully!"
              << std::endl;


    // Step 2: Start Python spelling service

    PythonService python;

    if (!python.start())
    {
        std::cout << "Error: Could not start Python service!"
                  << std::endl;
        return 1;
    }

    std::cout << "Python spelling service started successfully!"
              << std::endl;


    // Step 3: Keep accepting user input

    while (true)
    {
        std::string input_text;

        std::cout << "\nEnter your text (type exit to quit): ";

        std::getline(std::cin, input_text);

        // Convert input to lowercase

        for (char& ch : input_text)
        {
            ch = static_cast<char>(
                std::tolower(static_cast<unsigned char>(ch))
            );
        }

        if (input_text == "exit")
        {
            std::cout << "Predictive keyboard stopped."
                      << std::endl;
            break;
        }


        // Step 4: Send input to Python for spelling correction

        std::string corrected_text = python.correct(input_text);

        std::cout << "\nCorrected input: "
                  << corrected_text << std::endl;


        // Step 5: Separate corrected text into words

        std::istringstream input_stream(corrected_text);

        std::vector<std::string> words;
        std::string word;

        while (input_stream >> word)
        {
            words.push_back(word);
        }


        // Step 6: Store predictions

        std::vector<std::pair<std::string, double>> predictions;


        // Step 7: Try trigram prediction

        if (words.size() >= 2)
        {
            std::string word1 = words[words.size() - 2];
            std::string word2 = words[words.size() - 1];

            for (const auto& item : model["trigram"])
            {
                if (item["word1"] == word1 &&
                    item["word2"] == word2)
                {
                    predictions.push_back({
                        item["next_word"],
                        item["probability"]
                    });
                }
            }
        }


        // Step 8: Try bigram prediction

        if (predictions.empty() && !words.empty())
        {
            std::string previous_word = words.back();

            for (const auto& item : model["bigram"])
            {
                if (item["previous_word"] == previous_word)
                {
                    predictions.push_back({
                        item["next_word"],
                        item["probability"]
                    });
                }
            }
        }


        // Step 9: Try unigram prediction

        if (predictions.empty())
        {
            for (const auto& item : model["unigram"])
            {
                predictions.push_back({
                    item["word"],
                    item["probability"]
                });
            }
        }


        // Step 10: Sort predictions

        std::sort(
            predictions.begin(),
            predictions.end(),
            [](const auto& a, const auto& b)
            {
                return a.second > b.second;
            }
        );


        // Step 11: Display Top 3 predictions

        if (predictions.empty())
        {
            std::cout << "No prediction found."
                      << std::endl;
        }
        else
        {
            std::cout << "\nTop 3 predicted words:\n";

            int limit = std::min(
                3,
                static_cast<int>(predictions.size()));

            for (int i = 0; i < limit; i++)
            {
                std::cout << predictions[i].first << " : "
                          << predictions[i].second * 100
                          << "%" << std::endl;
            }
        }
    }

    // Step 12: Stop Python service

    python.stop();

    return 0;
}
