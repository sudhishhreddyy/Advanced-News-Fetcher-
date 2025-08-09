import requests
import tkinter as tk
from tkinter import ttk, messagebox, font
import webbrowser
from datetime import datetime, timedelta
import threading
from PIL import Image, ImageTk
import io

class NewsApp:
    def __init__(self, root):
        self.root = root
        self.API_KEY = "6798fae2e85f4a52ac0e8da927faf7e5"
        self.current_articles = []
        self.setup_ui()
        
    def setup_ui(self):
        self.root.title("📰 Advanced News Fetcher")
        self.root.geometry("900x700")
        self.root.configure(bg='#1a1a2e')
        
        # Configure styles
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Header.TLabel', background='#16213e', foreground='#e94560', 
                       font=('Arial', 16, 'bold'))
        style.configure('Search.TButton', background='#e94560', foreground='white',
                       font=('Arial', 10, 'bold'))
        style.configure('Filter.TCombobox', fieldbackground='#0f3460')
        
        # Header
        header_frame = tk.Frame(self.root, bg='#16213e', height=80)
        header_frame.pack(fill='x', pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="📰 Advanced News Fetcher", 
                              font=('Arial', 20, 'bold'), bg='#16213e', fg='#e94560')
        title_label.pack(pady=20)
        
        # Search Frame
        search_frame = tk.Frame(self.root, bg='#1a1a2e')
        search_frame.pack(fill='x', padx=20, pady=10)
        
        # Search input row
        input_row = tk.Frame(search_frame, bg='#1a1a2e')
        input_row.pack(fill='x', pady=5)
        
        tk.Label(input_row, text="🔍 Search Topic:", font=('Arial', 12, 'bold'), 
                bg='#1a1a2e', fg='#ffffff').pack(side='left', padx=(0, 10))
        
        self.query_entry = tk.Entry(input_row, width=30, font=('Arial', 12), 
                                   bg='#0f3460', fg='white', insertbackground='white')
        self.query_entry.pack(side='left', padx=5)
        self.query_entry.bind('<Return>', lambda e: self.fetch_news())
        
        self.search_button = tk.Button(input_row, text="🔍 Search", font=('Arial', 12, 'bold'),
                                      bg='#e94560', fg='white', command=self.fetch_news,
                                      relief='flat', padx=20)
        self.search_button.pack(side='left', padx=10)
        
        # Filters row
        filter_row = tk.Frame(search_frame, bg='#1a1a2e')
        filter_row.pack(fill='x', pady=10)
        
        # Language filter
        tk.Label(filter_row, text="🌐 Language:", font=('Arial', 10), 
                bg='#1a1a2e', fg='#ffffff').pack(side='left', padx=(0, 5))
        self.language_var = tk.StringVar(value="en")
        language_combo = ttk.Combobox(filter_row, textvariable=self.language_var, 
                                     values=["en", "es", "fr", "de", "it", "pt", "ru", "zh"], 
                                     width=8, state="readonly")
        language_combo.pack(side='left', padx=5)
        
        # Sort by filter
        tk.Label(filter_row, text="📊 Sort by:", font=('Arial', 10), 
                bg='#1a1a2e', fg='#ffffff').pack(side='left', padx=(10, 5))
        self.sort_var = tk.StringVar(value="publishedAt")
        sort_combo = ttk.Combobox(filter_row, textvariable=self.sort_var,
                                 values=["publishedAt", "relevancy", "popularity"],
                                 width=12, state="readonly")
        sort_combo.pack(side='left', padx=5)
        
        # Date filter
        tk.Label(filter_row, text="📅 From:", font=('Arial', 10), 
                bg='#1a1a2e', fg='#ffffff').pack(side='left', padx=(10, 5))
        self.date_var = tk.StringVar(value="7")
        date_combo = ttk.Combobox(filter_row, textvariable=self.date_var,
                                 values=["1", "3", "7", "14", "30"],
                                 width=8, state="readonly")
        date_combo.pack(side='left', padx=5)
        tk.Label(filter_row, text="days ago", font=('Arial', 10), 
                bg='#1a1a2e', fg='#ffffff').pack(side='left', padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(search_frame, mode='indeterminate')
        self.progress.pack(fill='x', pady=10)
        self.progress.pack_forget()  # Initially hidden
        
        # Status label
        self.status_label = tk.Label(search_frame, text="Ready to search...", 
                                    font=('Arial', 10), bg='#1a1a2e', fg='#0eaaa7')
        self.status_label.pack(pady=5)
        
        # Results frame with scrollbar
        self.setup_scrollable_frame()
        
        # Bottom info frame
        bottom_frame = tk.Frame(self.root, bg='#16213e', height=30)
        bottom_frame.pack(fill='x', side='bottom')
        bottom_frame.pack_propagate(False)
        
        info_label = tk.Label(bottom_frame, text="Powered by NewsAPI.org", 
                             font=('Arial', 9), bg='#16213e', fg='#888888')
        info_label.pack(pady=5)
    
    def setup_scrollable_frame(self):
        # Main container for canvas and scrollbar
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Canvas and scrollbar
        self.canvas = tk.Canvas(main_frame, bg='#1a1a2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.canvas.yview)
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        self.canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Scrollable frame
        self.result_frame = tk.Frame(self.canvas, bg='#1a1a2e')
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.result_frame, anchor='nw')
        
        # Bind events
        self.result_frame.bind('<Configure>', self.on_frame_configure)
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
    
    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
    
    def on_canvas_configure(self, event):
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_frame, width=canvas_width)
    
    def on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    
    def fetch_news(self):
        query = self.query_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Error", "Please enter a search term.")
            return
        
        # Start loading animation
        self.show_loading(True)
        self.search_button.config(state='disabled')
        
        # Run in separate thread to prevent UI freezing
        thread = threading.Thread(target=self.fetch_news_thread, args=(query,))
        thread.daemon = True
        thread.start()
    
    def fetch_news_thread(self, query):
        try:
            # Calculate date
            days_back = int(self.date_var.get())
            from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            
            url = f"https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'from': from_date,
                'sortBy': self.sort_var.get(),
                'language': self.language_var.get(),
                'apiKey': self.API_KEY,
                'pageSize': 50
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Schedule UI update in main thread
            self.root.after(0, self.update_results, data)
            
        except Exception as e:
            self.root.after(0, self.show_error, str(e))
    
    def update_results(self, data):
        self.show_loading(False)
        self.search_button.config(state='normal')
        
        articles = data.get('articles', [])
        self.current_articles = articles
        
        # Clear previous results
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        
        if not articles:
            self.show_no_results()
            return
        
        # Show results count
        count_label = tk.Label(self.result_frame, 
                              text=f"📊 Found {len(articles)} articles", 
                              font=('Arial', 14, 'bold'), bg='#1a1a2e', fg='#0eaaa7')
        count_label.pack(pady=10)
        
        # Display articles
        for index, article in enumerate(articles[:20]):  # Show top 20
            self.create_article_card(article, index)
        
        self.status_label.config(text=f"Loaded {min(20, len(articles))} articles", fg='#0eaaa7')
    
    def create_article_card(self, article, index):
        # Article container
        article_frame = tk.Frame(self.result_frame, bg='#0f3460', relief='solid', bd=1)
        article_frame.pack(fill='x', padx=10, pady=8)
        
        # Hover effects
        def on_enter(e):
            article_frame.config(bg='#16213e')
        def on_leave(e):
            article_frame.config(bg='#0f3460')
        
        article_frame.bind('<Enter>', on_enter)
        article_frame.bind('<Leave>', on_leave)
        
        # Content frame
        content_frame = tk.Frame(article_frame, bg='#0f3460')
        content_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Title
        title = article.get('title', 'No title')[:100] + ('...' if len(article.get('title', '')) > 100 else '')
        title_label = tk.Label(content_frame, text=title, 
                              font=('Arial', 13, 'bold'), bg='#0f3460', fg='#ffffff',
                              wraplength=700, justify='left', cursor='hand2')
        title_label.pack(anchor='w', pady=(0, 8))
        
        # Source and date row
        info_frame = tk.Frame(content_frame, bg='#0f3460')
        info_frame.pack(fill='x', pady=(0, 8))
        
        source = article.get('source', {}).get('name', 'Unknown')
        published = article.get('publishedAt', '')
        if published:
            try:
                pub_date = datetime.fromisoformat(published.replace('Z', '+00:00'))
                pub_str = pub_date.strftime('%b %d, %Y at %I:%M %p')
            except:
                pub_str = published[:10]
        else:
            pub_str = 'Unknown date'
        
        tk.Label(info_frame, text=f"📰 {source}", font=('Arial', 9), 
                bg='#0f3460', fg='#e94560').pack(side='left')
        tk.Label(info_frame, text=f"🕒 {pub_str}", font=('Arial', 9), 
                bg='#0f3460', fg='#888888').pack(side='right')
        
        # Description
        description = article.get('description', 'No description available')
        if description and len(description) > 200:
            description = description[:200] + '...'
        
        desc_label = tk.Label(content_frame, text=description, 
                             font=('Arial', 10), bg='#0f3460', fg='#cccccc',
                             wraplength=700, justify='left')
        desc_label.pack(anchor='w', pady=(0, 10))
        
        # Button frame
        button_frame = tk.Frame(content_frame, bg='#0f3460')
        button_frame.pack(fill='x')
        
        # Read more button
        url = article.get('url', '')
        if url:
            read_button = tk.Button(button_frame, text="📖 Read Full Article", 
                                   font=('Arial', 9, 'bold'), bg='#e94560', fg='white',
                                   command=lambda: webbrowser.open(url), relief='flat',
                                   padx=15, pady=5)
            read_button.pack(side='left')
            
            # Bind click events to title as well
            title_label.bind('<Button-1>', lambda e: webbrowser.open(url))
        
        # Article number
        number_label = tk.Label(button_frame, text=f"#{index + 1}", 
                               font=('Arial', 9, 'bold'), bg='#0f3460', fg='#888888')
        number_label.pack(side='right')
    
    def show_loading(self, show):
        if show:
            self.progress.pack(fill='x', pady=10)
            self.progress.start(10)
            self.status_label.config(text="🔄 Fetching latest news...", fg='#e94560')
        else:
            self.progress.stop()
            self.progress.pack_forget()
    
    def show_error(self, error_msg):
        self.show_loading(False)
        self.search_button.config(state='normal')
        self.status_label.config(text="❌ Error occurred", fg='#ff4757')
        messagebox.showerror("Error", f"Failed to fetch news:\n{error_msg}")
    
    def show_no_results(self):
        self.status_label.config(text="😔 No articles found", fg='#ffa726')
        no_result_label = tk.Label(self.result_frame, 
                                  text="🔍 No articles found for your search.\nTry different keywords or adjust filters.", 
                                  font=('Arial', 14), bg='#1a1a2e', fg='#888888',
                                  justify='center')
        no_result_label.pack(expand=True, pady=50)

def main():
    root = tk.Tk()
    app = NewsApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()



