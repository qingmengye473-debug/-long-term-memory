import struct
import io
import nbtlib


def decode_layer(data, pos):
    start = pos
    header = data[pos]
    pos += 1

    bits = header >> 1
    palette_type = header & 1

    if bits == 0:
        indices = [0] * 4096
        count = 1
        packed = b""
        count_raw = b""
    else:
        if palette_type != 0:
            raise ValueError("暂不支持 Runtime Palette")

        per_word = 32 // bits
        words = (4096 + per_word - 1) // per_word
        size = words * 4

        packed = data[pos:pos + size]
        if len(packed) != size:
            raise ValueError("Packed 数据长度异常")
        pos += size

        indices = []
        mask = (1 << bits) - 1

        for i in range(4096):
            wi = i // per_word
            shift = (i % per_word) * bits
            word = struct.unpack_from("<I", packed, wi * 4)[0]
            indices.append((word >> shift) & mask)

        count_raw = data[pos:pos + 4]
        if len(count_raw) != 4:
            raise ValueError("Palette 数量字段缺失")

        count = struct.unpack("<I", count_raw)[0]
        pos += 4

    palette = []
    raw_entries = []

    if count < 1 or count > 100000:
        raise ValueError(f"Palette 数量异常: {count}")

    stream = io.BytesIO(data[pos:])

    for _ in range(count):
        start_entry = stream.tell()
        nbt = nbtlib.File.parse(stream, byteorder="little")
        end_entry = stream.tell()

        raw = stream.getvalue()[start_entry:end_entry]

        if str(nbt["name"]) == "":
            raise ValueError("Palette 方块名称为空")

        palette.append(nbt)
        raw_entries.append(raw)

    pos += stream.tell()

    if len(indices) != 4096:
        raise ValueError("索引数量异常")

    if any(i >= count for i in indices):
        raise ValueError("索引超出 Palette 范围")

    return {
        "header": header,
        "bits": bits,
        "palette_type": palette_type,
        "indices": indices,
        "palette": palette,
        "raw_header": bytes([header]),
        "raw_packed": packed,
        "raw_count": count_raw,
        "raw_entries": raw_entries,
        "raw_layer": data[start:pos],
    }, pos


def decode_subchunk(data):
    if len(data) < 3:
        raise ValueError("Subchunk 数据过短")

    if data[0] != 9:
        raise ValueError(f"不支持 Subchunk 版本: {data[0]}")

    layer_count = data[1]
    sy = struct.unpack_from("b", data, 2)[0]

    pos = 3
    layers = []

    for _ in range(layer_count):
        layer, pos = decode_layer(data, pos)
        layers.append(layer)

    if pos != len(data):
        raise ValueError(f"尾随字节: {len(data) - pos}")

    return {
        "version": data[0],
        "layer_count": layer_count,
        "sy": sy,
        "layers": layers,
        "prefix": data[:3],
    }


def encode_layer(layer):
    return b"".join([
        layer["raw_header"],
        layer["raw_packed"],
        layer["raw_count"],
        *layer["raw_entries"],
    ])


def encode_subchunk(subchunk):
    result = bytearray(subchunk["prefix"])

    for layer in subchunk["layers"]:
        result.extend(encode_layer(layer))

    return bytes(result)


def world_to_index(lx, ly, lz):
    if not all(0 <= v < 16 for v in (lx, ly, lz)):
        raise ValueError("局部坐标超出范围")

    return lx * 256 + lz * 16 + ly


def index_to_local(i):
    if not 0 <= i < 4096:
        raise ValueError("索引超出范围")

    return i // 256, i % 16, (i // 16) % 16
