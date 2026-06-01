#include <iostream>
#include <string>
#include <random>

std::string generate_password(int length = 16, bool use_upper = true,
                               bool use_lower = true, bool use_digits = true,
                               bool use_symbols = false) {
    std::string pool;
    if (use_upper)   pool += "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    if (use_lower)   pool += "abcdefghijklmnopqrstuvwxyz";
    if (use_digits)  pool += "0123456789";
    if (use_symbols) pool += "!@#$%^&*()-_=+[]{}|;:,.<>?";

    if (pool.empty()) throw std::runtime_error("Выберите хотя бы один тип символов");

    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dist(0, pool.size() - 1);

    std::string password;
    for (int i = 0; i < length; i++)
        password += pool[dist(gen)];

    return password;
}

int main() {
    std::cout << generate_password(20, true, true, true, true) << std::endl;
}