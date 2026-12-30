import io
import struct
import nbtlib

from subchunk_encoder import decode_subchunk


def _tag_identity(tag):
    if isinstance(tag, nbtlib.Compound):
        return (
            "Compound",
            tuple(
                (key, _tag_identity(value))
                for key, value in sorted(tag.items())
            )
        )

    if isinstance(tag, nbtlib.List):
        return (
            "List",
            tag.subtype.__name__,
            tuple(_tag_identity(value) for value in tag)
        )

    if hasattr(tag, "unpack"):
        return (type(tag).__name__, tag.unpack())

    return (type(tag).__name__, tag)


def identity(entry):
    return (
        str(entry["name"]),
        _tag_identity(entry["states"]),
        int(entry["version"])
    )


def serialize_entry(entry):
    stream = io.BytesIO()
    entry.write(stream, byteorder="little")
    return stream.getvalue()


def find_or_insert(layer, entry):
    key = identity(entry)

    if len(layer["palette"]) != len(layer["raw_entries"]):
        raise ValueError("Palette与原始NBT数量不一致")

    for i, old in enumerate(layer["palette"]):
        if identity(old) == key:
            return i, False

    raw = serialize_entry(entry)

    layer["palette"].append(entry)
    layer["raw_entries"].append(raw)

    return len(layer["palette"]) - 1, True


def set_block(layer, index, entry):
    if not 0 <= index < 4096:
        raise ValueError("方块索引超出范围")

    palette_index, added = find_or_insert(layer, entry)
    layer["indices"][index] = palette_index

    return palette_index, added


def reorder_palette(layer, order):
    count = len(layer["palette"])

    if sorted(order) != list(range(count)):
        raise ValueError("Palette重排列表不是有效排列")

    mapping = {
        old_index: new_index
        for new_index, old_index in enumerate(order)
    }

    layer["palette"] = [
        layer["palette"][i] for i in order
    ]

    layer["raw_entries"] = [
        layer["raw_entries"][i] for i in order
    ]

    layer["indices"] = [
        mapping[i] for i in layer["indices"]
    ]


def choose_bits(old_bits, palette_count):
    if palette_count < 1:
        raise ValueError("Palette不能为空")

    minimum = (
        0 if palette_count == 1
        else (palette_count - 1).bit_length()
    )

    bits = max(old_bits, minimum)

    if bits > 32:
        raise ValueError("位宽超过当前编码器支持范围")

    return bits


def pack_indices(indices, bits, palette_count):
    if len(indices) != 4096:
        raise ValueError("索引数量必须为4096")

    if any(
        not isinstance(i, int) or i < 0 or i >= palette_count
        for i in indices
    ):
        raise ValueError("存在无效Palette索引")

    if bits == 0:
        if palette_count != 1 or any(indices):
            raise ValueError("bits=0只能用于单项Palette")
        return b""

    per_word = 32 // bits
    words = [0] * ((4096 + per_word - 1) // per_word)
    mask = (1 << bits) - 1

    for i, value in enumerate(indices):
        if value > mask:
            raise ValueError("索引超出当前位宽")

        wi = i // per_word
        shift = (i % per_word) * bits
        words[wi] |= value << shift

    return b"".join(
        struct.pack("<I", word) for word in words
    )


def encode_layer(layer):
    if layer["palette_type"] != 0:
        raise ValueError("暂不支持Runtime Palette")

    palette = layer["palette"]
    raw_entries = layer["raw_entries"]

    if len(palette) != len(raw_entries):
        raise ValueError("Palette与NBT数量不一致")

    count = len(palette)

    if count < 1 or count > 100000:
        raise ValueError("Palette数量异常")

    bits = choose_bits(layer["bits"], count)

    packed = pack_indices(
        layer["indices"],
        bits,
        count
    )

    header = bytes([(bits << 1) | layer["palette_type"]])

    if bits == 0:
        count_raw = b""
    else:
        count_raw = struct.pack("<I", count)

    return b"".join([
        header,
        packed,
        count_raw,
        *raw_entries
    ])


def encode_subchunk(subchunk):
    if len(subchunk["prefix"]) != 3:
        raise ValueError("Subchunk前缀长度异常")

    if len(subchunk["layers"]) != subchunk["layer_count"]:
        raise ValueError("Layer数量与前缀不一致")

    result = bytearray(subchunk["prefix"])

    for layer in subchunk["layers"]:
        result.extend(encode_layer(layer))

    return bytes(result)
