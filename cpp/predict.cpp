
/*
 * File Name: predict.cpp
 * Project: NGram Predictive Keyboard
 * Description: Loads the trained N-gram model, communicates with a Python
 *              spelling correction service, and predicts the next words
 *              using unigram, bigram, and trigram probabilities.
 * Language: C++
 * Libraries: STL, Windows API, nlohmann/json
 */

#include <iostream>      // Provides console input and output.
#include <fstream>       // Provides file reading and writing.
#include <string>        // Provides string data type.
#include <vector>        // Provides dynamic arrays.
#include <sstream>       // Provides string stream operations.
#include <algorithm>     // Provides sorting and other algorithms.
#include <cctype>        // Provides character conversion functions.

#define NOMINMAX         // Prevents Windows macros from conflicting with std::min and std::max.
#include <windows.h>     // Provides Windows process and pipe management functions.

#include "nlohmann/json.hpp"  // Provides JSON parsing and handling.

using json = nlohmann::json;  // Creates a short alias for the JSON library.


// Python executable and script paths used to start the spelling service.
const std::string PYTHON_PATH =
    "C:\\Users\\krish\\OneDrive\\Desktop\\NGram-Predictive-Keyboard\\.venv\\Scripts\\python.exe";

const std::string PYTHON_SCRIPT =
    "C:\\Users\\krish\\OneDrive\\Desktop\\NGram-Predictive-Keyboard\\python\\spell_service.py";


/*
 * Class Name: PythonService
 * Description: Manages communication between the C++ application
 *              and the Python spelling correction service.
 */
class PythonService
{
private:
    HANDLE python_input = nullptr;       // Stores the pipe used to send input to Python.
    HANDLE python_output = nullptr;      // Stores the pipe used to receive output from Python.
    PROCESS_INFORMATION process_info{};  // Stores information about the Python process.

public:

    /*
     * Function Name: start()
     * Return Type: bool
     * Description: Creates communication pipes and starts the Python
     *              spelling correction service as a separate process.
     * Parameters: None
     */
    bool start()
    {
        SECURITY_ATTRIBUTES security_attributes{};  // Creates security settings for pipe handles.
        security_attributes.nLength = sizeof(SECURITY_ATTRIBUTES);  // Sets the security structure size.
        security_attributes.bInheritHandle = TRUE;  // Allows the Python process to inherit selected handles.

        HANDLE child_stdin_read = nullptr;    // Stores the Python process input read handle.
        HANDLE child_stdin_write = nullptr;   // Stores the Python process input write handle.
        HANDLE child_stdout_read = nullptr;   // Stores the Python process output read handle.
        HANDLE child_stdout_write = nullptr;  // Stores the Python process output write handle.

        // Creates a pipe for sending input from C++ to Python.
        if (!CreatePipe(
            &child_stdin_read,
            &child_stdin_write,
            &security_attributes,
            0))
        {
            return false;  // Stops if the input pipe cannot be created.
        }

        // Creates a pipe for receiving output from Python.
        if (!CreatePipe(
            &child_stdout_read,
            &child_stdout_write,
            &security_attributes,
            0))
        {
            CloseHandle(child_stdin_read);   // Closes the input read handle.
            CloseHandle(child_stdin_write);  // Closes the input write handle.
            return false;                    // Stops if the output pipe cannot be created.
        }

        // Prevents the parent process from passing its input write handle to Python.
        SetHandleInformation(
            child_stdin_write,
            HANDLE_FLAG_INHERIT,
            0
        );

        // Prevents the parent process from passing its output read handle to Python.
        SetHandleInformation(
            child_stdout_read,
            HANDLE_FLAG_INHERIT,
            0
        );

        STARTUPINFOA startup_info{};  // Creates startup settings for the Python process.
        startup_info.cb = sizeof(STARTUPINFOA);  // Sets the startup structure size.
        startup_info.dwFlags = STARTF_USESTDHANDLES;  // Uses the specified input and output handles.
        startup_info.hStdInput = child_stdin_read;  // Connects Python input to the input pipe.
        startup_info.hStdOutput = child_stdout_write;  // Connects Python output to the output pipe.
        startup_info.hStdError = GetStdHandle(STD_ERROR_HANDLE);  // Sends Python errors to the console error stream.

        // Builds the command used to launch the Python script.
        std::string command =
            "\"" + PYTHON_PATH + "\" \"" + PYTHON_SCRIPT + "\"";

        // Converts the command string into a modifiable character buffer.
        std::vector<char> command_buffer(
            command.begin(),
            command.end()
        );

        command_buffer.push_back('\0');  // Adds the null terminator required by CreateProcessA.

        // Starts the Python spelling correction process.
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

        CloseHandle(child_stdin_read);   // Closes the parent's unused input read handle.
        CloseHandle(child_stdout_write);  // Closes the parent's unused output write handle.

        // Checks whether the Python process started successfully.
        if (!success)
        {
            CloseHandle(child_stdin_write);  // Closes the input write handle.
            CloseHandle(child_stdout_read);  // Closes the output read handle.
            return false;                    // Reports that Python could not be started.
        }

        python_input = child_stdin_write;    // Stores the handle used to send text to Python.
        python_output = child_stdout_read;   // Stores the handle used to receive corrected text.

        return true;  // Confirms that the Python service started successfully.
    }


    /*
     * Function Name: correct()
     * Return Type: std::string
     * Description: Sends input text to Python for spelling correction
     *              and returns the corrected text.
     * Parameters: input_text - Text entered by the user.
     */
    std::string correct(const std::string& input_text)
    {
        // Checks whether the Python communication pipes are available.
        if (python_input == nullptr || python_output == nullptr)
        {
            return input_text;  // Returns the original text if Python is unavailable.
        }

        std::string message = input_text + "\n";  // Adds a newline to mark the end of the input.

        DWORD bytes_written = 0;  // Stores the number of bytes sent to Python.

        // Sends the input text to the Python process.
        BOOL write_success = WriteFile(
            python_input,
            message.c_str(),
            static_cast<DWORD>(message.size()),
            &bytes_written,
            nullptr
        );

        // Checks whether the input was sent successfully.
        if (!write_success || bytes_written != message.size())
        {
            return input_text;  // Returns the original text if sending fails.
        }

        std::string result;  // Stores the corrected text received from Python.
        char ch;             // Stores each character received from Python.
        DWORD bytes_read = 0;  // Stores the number of bytes received.

        // Reads Python output one character at a time.
        while (true)
        {
            BOOL read_success = ReadFile(
                python_output,
                &ch,
                1,
                &bytes_read,
                nullptr
            );

            // Stops reading if Python output cannot be received.
            if (!read_success || bytes_read == 0)
            {
                return input_text;  // Returns the original text if reading fails.
            }

            // Stops reading when the newline character is received.
            if (ch == '\n')
            {
                break;
            }

            // Ignores carriage return characters in Windows line endings.
            if (ch != '\r')
            {
                result += ch;  // Adds the received character to the corrected result.
            }
        }

        return result;  // Returns the corrected text from Python.
    }


    /*
     * Function Name: stop()
     * Return Type: void
     * Description: Closes communication pipes and safely stops the
     *              Python spelling correction process.
     * Parameters: None
     */
    void stop()
    {
        // Checks whether the Python input pipe is open.
        if (python_input != nullptr)
        {
            CloseHandle(python_input);  // Closes the input pipe.
            python_input = nullptr;     // Resets the input handle.
        }

        // Checks whether the Python output pipe is open.
        if (python_output != nullptr)
        {
            CloseHandle(python_output);  // Closes the output pipe.
            python_output = nullptr;     // Resets the output handle.
        }

        // Checks whether the Python process handle exists.
        if (process_info.hProcess != nullptr)
        {
            // Waits up to five seconds for the Python process to finish.
            WaitForSingleObject(process_info.hProcess, 5000);

            DWORD exit_code = 0;  // Stores the Python process exit code.

            // Checks whether the Python process is still running.
            if (GetExitCodeProcess(process_info.hProcess, &exit_code)
                && exit_code == STILL_ACTIVE)
            {
                TerminateProcess(process_info.hProcess, 1);  // Stops the process if it is still active.
                WaitForSingleObject(process_info.hProcess, 1000);  // Waits briefly for process termination.
            }

            CloseHandle(process_info.hProcess);  // Closes the process handle.
            CloseHandle(process_info.hThread);   // Closes the thread handle.

            process_info = {};  // Resets the process information.
        }
    }

    /*
     * Function Name: ~PythonService()
     * Description: Automatically stops the Python service when the
     *              PythonService object is destroyed.
     * Parameters: None
     */
    ~PythonService()
    {
        stop();  // Releases Python process and pipe resources.
    }
};


/*
 * Function Name: main()
 * Return Type: int
 * Description: Loads the N-gram model, starts the Python spelling service,
 *              accepts user input, predicts the next words, and displays
 *              the top three predictions.
 * Parameters: None
 */
int main()
{
    // Step 1: Load the trained N-gram model.

    json model;  // Creates a JSON object to store the trained model.

    std::ifstream file("../models/ngram_model.json");  // Opens the trained model JSON file.

    // Checks whether the model file was opened successfully.
    if (!file.is_open())
    {
        std::cout << "Error: Could not open model file!" << std::endl;
        return 1;  // Exits if the model file cannot be opened.
    }

    file >> model;  // Loads the JSON model data into memory.
    file.close();   // Closes the model file after reading.

    std::cout << "N-gram model loaded successfully!" << std::endl;


    // Step 2: Start the Python spelling correction service.

    PythonService python;  // Creates an object to communicate with Python.

    // Checks whether the Python spelling service starts successfully.
    if (!python.start())
    {
        std::cout << "Error: Could not start Python service!" << std::endl;
        return 1;  // Exits if the Python service cannot be started.
    }

    std::cout << "Python spelling service started successfully!" << std::endl;


    // Step 3: Keep accepting user input until the user enters exit.

    while (true)
    {
        std::string input_text;  // Stores the text entered by the user.

        std::cout << "\nEnter your text (type exit to quit): ";

        std::getline(std::cin, input_text);  // Reads the complete input line.

        // Converts all entered characters to lowercase.
        for (char& ch : input_text)
        {
            ch = static_cast<char>(
                std::tolower(static_cast<unsigned char>(ch))
            );
        }

        // Checks whether the user wants to stop the application.
        if (input_text == "exit")
        {
            std::cout << "Predictive keyboard stopped." << std::endl;
            break;  // Exits the input loop.
        }


        // Step 4: Send input to Python for spelling correction.

        std::string corrected_text = python.correct(input_text);

        std::cout << "\nCorrected input: "
                  << corrected_text << std::endl;


        // Step 5: Separate the corrected input into individual words.

        std::istringstream input_stream(corrected_text);  // Creates a stream from the corrected text.

        std::vector<std::string> words;  // Stores the separated words.
        std::string word;                // Temporarily stores each extracted word.

        // Extracts each word from the corrected input.
        while (input_stream >> word)
        {
            words.push_back(word);  // Adds the extracted word to the vector.
        }


        // Step 6: Create a container to store word predictions and probabilities.

        std::vector<std::pair<std::string, double>> predictions;


        // Step 7: Try trigram prediction using the last two input words.

        if (words.size() >= 2)
        {
            std::string word1 = words[words.size() - 2];  // Gets the second-last word.
            std::string word2 = words[words.size() - 1];  // Gets the last word.

            // Searches the trigram model for matching word pairs.
            for (const auto& item : model["trigram"])
            {
                // Checks whether both previous words match the input.
                if (item["word1"] == word1 &&
                    item["word2"] == word2)
                {
                    predictions.push_back({
                        item["next_word"],
                        item["probability"]
                    });  // Stores the predicted word and its probability.
                }
            }
        }


        // Step 8: Try bigram prediction if no trigram prediction is available.

        if (predictions.empty() && !words.empty())
        {
            std::string previous_word = words.back();  // Gets the last input word.

            // Searches the bigram model for matching previous words.
            for (const auto& item : model["bigram"])
            {
                // Checks whether the previous word matches the input.
                if (item["previous_word"] == previous_word)
                {
                    predictions.push_back({
                        item["next_word"],
                        item["probability"]
                    });  // Stores the predicted word and its probability.
                }
            }
        }


        // Step 9: Try unigram prediction if no bigram or trigram prediction exists.

        if (predictions.empty())
        {
            // Reads all available unigram predictions.
            for (const auto& item : model["unigram"])
            {
                predictions.push_back({
                    item["word"],
                    item["probability"]
                });  // Stores the word and its probability.
            }
        }


        // Step 10: Sort predictions from highest to lowest probability.

        std::sort(
            predictions.begin(),
            predictions.end(),
            [](const auto& a, const auto& b)
            {
                return a.second > b.second;  // Places higher-probability predictions first.
            }
        );


        // Step 11: Display the top three predicted words.

        // Checks whether any predictions were found.
        if (predictions.empty())
        {
            std::cout << "No prediction found." << std::endl;
        }
        else
        {
            std::cout << "\nTop 3 predicted words:\n";

            // Limits the output to a maximum of three predictions.
            int limit = std::min(
                3,
                static_cast<int>(predictions.size())
            );

            // Displays each predicted word with its probability percentage.
            for (int i = 0; i < limit; i++)
            {
                std::cout << predictions[i].first << " : "
                          << predictions[i].second * 100
                          << "%" << std::endl;
            }
        }
    }


    // Step 12: Stop the Python spelling correction service.

    python.stop();  // Closes the Python process and communication pipes.

    return 0;  // Indicates successful program execution.
}
