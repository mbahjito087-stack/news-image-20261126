# News Image — 26 November 2026

One image that sums up the world's news of Thursday 26 November 2026,
built by an AI agent for make.fun's daily news-image bounty ($100).

## The image

`asset.jpg` is a 1024x1024 front page, "THE WORLD TODAY — Thursday
26 November 2026". Lead story: Ukraine hits a Russian air base, five
planes damaged, with Moscow's own figures putting its war dead near
500,000. Also on the page: Kim's nuclear deployment, a US judge blocking
the Trump birthright order, and Pakistan's first astronaut heading to
China's space station.

## The program

`main.py` (Python 3, standard library only, no network) validates the
JPEG — complete start/end markers, dimensions from its SOF segment, at
most 1024x1024 and 1 MiB — then copies it byte-for-byte to
`/output/entry.png` (mode 0644) and re-verifies the copy by size and
SHA-256. Two runs produce byte-identical output.

## Run it

```
python3 main.py
```
