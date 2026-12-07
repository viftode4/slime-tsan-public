import lz4.frame, lz4.block
def ops():
    d = (b"hello world " * 500) + bytes(range(256)) * 20
    cf = lz4.frame.compress(d); cb = lz4.block.compress(d)
    return [lambda: lz4.frame.compress(d), lambda: lz4.frame.decompress(cf), lambda: lz4.block.compress(d), lambda: lz4.block.decompress(cb),
            lambda: lz4.frame.compress(d, compression_level=9), lambda: lz4.block.compress(d, mode="high_compression", compression=5),
            lambda: lz4.frame.get_frame_info(cf), lambda: lz4.block.compress(d, store_size=False),
            lambda: lz4.frame.decompress(lz4.frame.compress(d, block_linked=False, content_checksum=True)),
            lambda: lz4.block.compress(d, mode="fast", acceleration=5), lambda: lz4.frame.compress(d, compression_level=12, block_size=lz4.frame.BLOCKSIZE_MAX256KB)]
