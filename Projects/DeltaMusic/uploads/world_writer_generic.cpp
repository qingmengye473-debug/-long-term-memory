#include <leveldb/db.h>
#include <leveldb/options.h>
#include <leveldb/iterator.h>
#include <fstream>
#include <iostream>
#include <cstdint>
#include <string>
#include <filesystem>
#include <vector>
#include <unordered_set>

bool read32(std::ifstream& f, uint32_t& v) {
    unsigned char b[4];
    if (!f.read(reinterpret_cast<char*>(b), 4)) return false;
    v = uint32_t(b[0]) | (uint32_t(b[1]) << 8) |
        (uint32_t(b[2]) << 16) | (uint32_t(b[3]) << 24);
    return true;
}

bool load_records(const std::string& path,
                  std::vector<std::pair<std::string,std::string>>& records) {
    std::ifstream in(path, std::ios::binary);
    if (!in) {
        std::cerr << "无法打开输入文件\n";
        return false;
    }

    std::unordered_set<std::string> keys;
    std::string previous;
    bool first = true;

    while (true) {
        uint32_t kl, vl;
        if (!read32(in, kl)) {
            if (in.eof() && !in.bad()) break;
            std::cerr << "Key长度读取失败\n";
            return false;
        }

        if (!read32(in, vl) ||
            kl == 0 || kl > 1024 * 1024 ||
            vl > 64 * 1024 * 1024) {
            std::cerr << "记录长度异常\n";
            return false;
        }

        std::string key(kl, '\0'), value(vl, '\0');
        if (!in.read(key.data(), kl) ||
            !in.read(value.data(), vl)) {
            std::cerr << "记录内容不完整\n";
            return false;
        }

        if (!first && !(previous < key)) {
            std::cerr << "Key未严格升序或存在重复\n";
            return false;
        }

        if (!keys.insert(key).second) {
            std::cerr << "发现重复Key\n";
            return false;
        }

        previous = key;
        first = false;
        records.emplace_back(std::move(key), std::move(value));
    }

    if (records.empty()) {
        std::cerr << "输入记录为空\n";
        return false;
    }

    return true;
}

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "用法: " << argv[0]
                  << " <records.bin> <new_database_path>\n";
        return 2;
    }

    const std::string input = argv[1];
    const std::string output = argv[2];

    if (!std::filesystem::is_regular_file(input)) {
        std::cerr << "输入文件不存在或不是普通文件\n";
        return 1;
    }

    if (std::filesystem::exists(output)) {
        std::cerr << "拒绝覆盖：输出路径已存在\n";
        return 1;
    }

    std::vector<std::pair<std::string,std::string>> records;
    if (!load_records(input, records)) return 1;

    std::cout << "输入记录数: " << records.size() << "\n";
    std::cout << "输入校验: PASS\n";

    leveldb::Options opt;
    opt.create_if_missing = true;
    opt.error_if_exists = true;
    opt.compression = leveldb::kNoCompression;

    leveldb::DB* db = nullptr;
    auto s = leveldb::DB::Open(opt, output, &db);
    if (!s.ok()) {
        std::cerr << "数据库创建失败: " << s.ToString() << "\n";
        return 1;
    }

    uint64_t written = 0;
    for (const auto& record : records) {
        s = db->Put(leveldb::WriteOptions(), record.first, record.second);
        if (!s.ok()) {
            std::cerr << "写入失败: " << s.ToString() << "\n";
            delete db;
            return 1;
        }
        ++written;
    }

    delete db;
    db = nullptr;

    opt.create_if_missing = false;
    opt.error_if_exists = false;

    s = leveldb::DB::Open(opt, output, &db);
    if (!s.ok()) {
        std::cerr << "重新打开失败: " << s.ToString() << "\n";
        return 1;
    }

    auto it = db->NewIterator(leveldb::ReadOptions());
    it->SeekToFirst();

    uint64_t verified = 0;
    bool match = true;

    for (const auto& record : records) {
        if (!it->Valid() ||
            it->key().ToString() != record.first ||
            it->value().ToString() != record.second) {
            match = false;
            break;
        }
        ++verified;
        it->Next();
    }

    if (it->Valid() || !it->status().ok()) match = false;

    delete it;
    delete db;

    std::cout << "写入记录数: " << written << "\n";
    std::cout << "逐条比对成功: " << verified << "\n";

    if (!match || verified != records.size()) {
        std::cerr << "FAIL：数据库往返校验失败\n";
        return 1;
    }

    std::cout << "PASS：全部Key和Value逐字节一致\n";
    return 0;
}
