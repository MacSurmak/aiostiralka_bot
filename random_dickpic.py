from icrawler.builtin import BingImageCrawler
import random
import os

def rdm():
    if os.path.isfile("import_photo/000001.jpg"):
                os.remove("import_photo/000001.jpg")
    ofs = random.randint(0, 1000)
    keywords = ['quieres','food', 'tasty food', 'roasted food', 'nugget', 'burger', 'rotten food', 'fucking food', 'fucking lobster food', 'fucking tasty food', 'mcdonalds food', 'fucking burger', 'rotten egg', 'пиздец']
    word = keywords[random.randint(0, len(keywords) - 1)]
    print(word)
    bing_crawler = BingImageCrawler(storage={'root_dir': 'import_photo'})
    bing_crawler.crawl(keyword=word, max_num=1, offset=ofs, file_idx_offset=0)
    return word