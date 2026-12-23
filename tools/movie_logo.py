"""Put the English series logo into the opening movie of a built image (tools/movie does the drawing and encoding).

The new movie goes into the old one's place, so it may not need more sectors. Both discs carry the same movie; the
result is kept in ~/.cache/tokimemo-vol3-movie, keyed by the inputs. Needs a C compiler (gcc) for the video code.

usage: movie_logo.py IMAGE.bin"""
import hashlib, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'movie')]
import cdsector, relocate
PATH = 'NAUTS/MOVIE/TKOPEN.AVI'
MD5 = '7875ceaba2eab4ae16cef45fc2bc930e'
CACHE = os.path.expanduser('~/.cache/tokimemo-vol3-movie')

def english(data, log=print):
    h = hashlib.sha1(data)
    for f in ('avi.py', 'logo.py', 'opening.py', 'tm.py', 'tm1.c'):
        h.update(open(os.path.join(HERE, 'movie', f), 'rb').read())
    cached = os.path.join(CACHE, h.hexdigest()[:16] + '.AVI')
    if os.path.exists(cached): return open(cached, 'rb').read()
    import opening
    room = (len(data) + 2047) // 2048 * 2048
    for lam in (1.0, 1.5, 2.0, 3.0, 5.0):                                # coarser until it fits
        new = opening.process(data, lam, log)
        if len(new) <= room: break
    else: raise ValueError('%d bytes do not fit into %d' % (len(new), room))
    os.makedirs(CACHE, exist_ok=True)
    with open(cached + '.tmp', 'wb') as f: f.write(new)
    os.replace(cached + '.tmp', cached)
    return new

def apply(img, data, log=print):
    """data: the movie from the original disc. Returns a line for the build log."""
    if hashlib.md5(data).hexdigest() != MD5: return 'left in Japanese (not the movie the logo was drawn for)'
    new = english(data, log)
    with open(img, 'rb') as f: rec, lba, size = relocate.find_record(f, PATH)
    room = (size + 2047) // 2048 * 2048
    assert len(new) <= room
    cdsector.patch(img, lba * 2048, new + b'\0' * (room - len(new)))
    cdsector.patch(img, rec + 10, struct.pack('<I', len(new)) + struct.pack('>I', len(new)))
    return 'English (%d of %d bytes)' % (len(new), room)

if __name__ == '__main__':
    import build_disc
    print(apply(sys.argv[1], build_disc.read_file(sys.argv[1], PATH)))
