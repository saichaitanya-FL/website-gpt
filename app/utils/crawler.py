import requests
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque
from urllib.robotparser import RobotFileParser
from typing import Dict

class WebsiteCrawler:
    def __init__(self):
        self.delay = 1
    
    def crawl(self, start_url: str, max_pages: int = 20) -> Dict[str, str]:
        """Crawl website and return extracted content"""
        start_url = self._normalize_url(start_url)
        domain = urlparse(start_url).netloc
        visited_urls = set()
        urls_to_visit = deque([start_url])
        crawled_pages = {}
        
        # Load robots.txt
        rp = RobotFileParser()
        robots_url = urljoin(start_url, "/robots.txt")
        try:
            rp.set_url(robots_url)
            rp.read()
        except Exception as e:
            print(f"Could not read robots.txt for {domain}: {e}")
        
        page_count = 0
        
        while urls_to_visit and page_count < max_pages:
            current_url = urls_to_visit.popleft()
            
            if current_url in visited_urls:
                continue
            
            if not rp.can_fetch("*", current_url):
                print(f"Skipping {current_url} due to robots.txt exclusion")
                visited_urls.add(current_url)
                continue
            
            print(f"Crawling: {current_url}")
            visited_urls.add(current_url)
            
            try:
                response = requests.get(current_url, timeout=10)
                response.raise_for_status()
                time.sleep(self.delay)
                
                soup = BeautifulSoup(response.text, 'html.parser')
                page_text = self._extract_clean_text(soup)
                crawled_pages[current_url] = page_text
                page_count += 1
                
                # Find new links
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    absolute_url = urljoin(current_url, href)
                    parsed_url = urlparse(absolute_url)
                    
                    if (parsed_url.netloc == domain and 
                        absolute_url not in visited_urls and 
                        absolute_url not in urls_to_visit and
                        not parsed_url.scheme.startswith(('mailto', 'tel')) and
                        not absolute_url.lower().endswith(('.pdf', '.jpg', '.png', '.gif', '.zip'))):
                        urls_to_visit.append(absolute_url)
                        
            except requests.exceptions.RequestException as e:
                print(f"Error crawling {current_url}: {e}")
            except Exception as e:
                print(f"Unexpected error for {current_url}: {e}")
        
        print(f"Finished crawling. Total pages: {len(crawled_pages)}")
        return crawled_pages
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL by adding https if no scheme"""
        if not urlparse(url).scheme:
            url = "https://" + url
        return urljoin(url, urlparse(url).path)
    
    def _extract_clean_text(self, soup) -> str:
        """Extract clean text from BeautifulSoup object"""
        for script in soup(["script", "style"]):
            script.extract()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        return text