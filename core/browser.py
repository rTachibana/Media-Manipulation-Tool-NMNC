import os
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException

PROFILE_DIR_NAME = "browser_profile"

class BrowserManager:
    def __init__(self):
        self.driver = None
        self.profile_path = os.path.join(os.getcwd(), PROFILE_DIR_NAME)
        if not os.path.exists(self.profile_path):
            os.makedirs(self.profile_path)

    def launch(self):
        if self.driver:
            return

        try:
            options = uc.ChromeOptions()
            options.add_argument(f"--user-data-dir={self.profile_path}")
            
            # undetected_chromedriver handles driver download automatically
            self.driver = uc.Chrome(options=options, use_subprocess=True)
            
        except Exception as e:
            print(f"Failed to launch browser: {e}")
            raise

    def close(self):
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None

    def navigate(self, url):
        if not self.driver:
            self.launch()
        try:
            self.driver.get(url)
        except WebDriverException as e:
            print(f"Navigation error: {e}")

    def play(self):
        if not self.driver:
            return
        script = """
        // YouTube / Generic Video
        var v = document.querySelector('video');
        if (v) { v.play(); }
        
        // Spotify Web Player
        var playBtn = document.querySelector('[data-testid="play-button"]'); 
        if (playBtn && playBtn.getAttribute('aria-label') === 'Play') {
            playBtn.click();
        }
        """
        try:
            self.driver.execute_script(script)
        except:
            pass

    def pause(self):
        if not self.driver:
            return
        script = """
        // YouTube / Generic Video
        var v = document.querySelector('video');
        if (v) { v.pause(); }

        // Spotify Web Player
        var pauseBtn = document.querySelector('[data-testid="play-button"]');
        if (pauseBtn && pauseBtn.getAttribute('aria-label') === 'Pause') {
            pauseBtn.click();
        }
        """
        try:
            self.driver.execute_script(script)
        except:
            pass

    def is_alive(self):
        if not self.driver:
            return False
        try:
            # Check if window is still open
            _ = self.driver.current_url
            return True
        except:
            return False

browser_manager = BrowserManager()
