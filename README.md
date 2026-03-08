# IP Geolocation Lookup Tool

**Educational Project with GUI Interface**

A Python application with Tkinter GUI for IP address geolocation lookups, featuring batch processing, history tracking, and statistics.

![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)
![License](https://img.shields.io/badge/license-Educational-green)

---

## 📋 Features

### 🔍 Single IP Lookup
- Look up any IP address for geolocation information
- Get your own public IP information with one click
- View country, city, ISP, coordinates
- Direct links to Google Maps and OpenStreetMap
- Automatic history saving

### 📦 Batch IP Lookup
- Process multiple IP addresses from a text file
- Real-time progress tracking
- Results displayed in organized table
- Export results to JSON format
- Automatic history saving for all lookups

### 📚 History Management
- View all previous lookups
- Search history by IP address
- Export history to JSON
- Clear history option
- Sorted by most recent

### 📊 Statistics Dashboard
- Total lookup count
- Unique IP count
- Country distribution chart
- Most common country analysis
- Visual progress bars

---

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- Internet connection for API requests

### Step 1: Install Python
Download from [python.org](https://www.python.org/downloads/)

### Step 2: Install Dependencies
```bash
pip install requests
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

**Note**: Tkinter usually comes pre-installed with Python. If not:
- **Windows/Mac**: Already included
- **Linux**: `sudo apt-get install python3-tk`

### Step 3: Run the Application
```bash
python main.py
```

---

## 💻 Usage Guide

### Tab 1: IP Lookup

**Single IP Lookup:**
1. Enter an IP address in the input field (default: 8.8.8.8)
2. Click "Lookup" button
3. View detailed geolocation information
4. Click "Open in Google Maps" to see location on map

**Lookup Your Own IP:**
1. Click "My IP" button
2. Application fetches your public IP automatically
3. Displays your location information

**Features:**
- Clear button to reset fields
- Automatic saving to history
- Manual save option available
- Direct map integration

### Tab 2: Batch Lookup

**Process Multiple IPs:**
1. Click "Browse" to select a text file with IP addresses
2. File format: One IP per line (see sample_ips.txt)
3. Click "Start Batch Lookup"
4. Watch real-time progress bar
5. Results populate in table format

**Export Results:**
- Click "Export Results to JSON"
- Choose save location
- All batch results saved in JSON format

**Sample File Format:**
```
8.8.8.8
1.1.1.1
208.67.222.222
# Comments start with #
```

### Tab 3: History

**View History:**
- Automatically displays all previous lookups
- Sorted by most recent first
- Shows timestamp, IP, country, city, ISP

**Search History:**
1. Enter IP address in search field
2. Click "Search"
3. View all lookups for that specific IP

**Manage History:**
- Click "Show All" to display complete history
- Click "Clear History" to delete all records
- Click "Export" to save history as JSON file

### Tab 4: Statistics

**View Analytics:**
- Total number of lookups performed
- Count of unique IP addresses
- Most frequently looked up country
- Top 10 countries with visual bars
- Percentage distribution

**Refresh:**
- Click "Refresh Statistics" to update data
- Updates automatically reflect new lookups

---

## 📸 Screenshots

### Main Interface
```
┌─────────────────────────────────────────────────────────┐
│  IP Geolocation Lookup Tool                             │
├─────────────────────────────────────────────────────────┤
│ [IP Lookup] [Batch Lookup] [History] [Statistics]      │
│                                                          │
│  IP Geolocation Lookup                                  │
│  Enter an IP address to get location information        │
│                                                          │
│  IP Address: [8.8.8.8        ] [Lookup] [My IP] [Clear]│
│                                                          │
│  ┌─ Results ──────────────────────────────────────────┐ │
│  │ ============================================         │ │
│  │ IP GEOLOCATION INFORMATION                          │ │
│  │ ============================================         │ │
│  │                                                      │ │
│  │ 📍 IP Address:     8.8.8.8                          │ │
│  │ 🌍 Country:        United States (US)               │ │
│  │ 🏙️  City:           Mountain View                    │ │
│  │ 📫 Region:         California                        │ │
│  │ ...                                                  │ │
│  └──────────────────────────────────────────────────── ┘ │
│                                                          │
│  [Open in Google Maps]  [Save to History]              │
└─────────────────────────────────────────────────────────┘
```

---

## 🎓 Technical Details

### API Used
**ip-api.com** - Free IP Geolocation API
- **Endpoint**: `http://ip-api.com/json/{ip}`
- **Rate Limit**: 45 requests/minute (free tier)
- **No API Key Required**
- **Data Provided**: Country, city, ISP, coordinates, timezone

### Data Storage
**JSON File Storage** (`geolocation_history.json`)
- Persistent storage across sessions
- Lightweight and portable
- Human-readable format
- Easy to backup and transfer

### Architecture
```
main.py (1,058 lines)
├── Config - Application settings
├── GeolocationService - API communication
├── HistoryManager - Data persistence
└── IPGeolocationApp - GUI interface
    ├── Lookup Tab
    ├── Batch Tab
    ├── History Tab
    └── Statistics Tab
```

### Threading
- API calls run in background threads
- GUI remains responsive during lookups
- Progress updates in real-time
- No freezing during batch operations

---

## 🎨 GUI Components

### Tkinter Widgets Used
- **Notebook** - Tab interface
- **Entry** - Text input fields
- **Button** - Action triggers
- **Treeview** - Table display for batch/history
- **ScrolledText** - Results display
- **Progressbar** - Batch progress indicator
- **Label** - Text display
- **Frame** - Layout containers

### Style Features
- Clean, modern interface
- Consistent color scheme
- Readable fonts (Arial, Courier)
- Intuitive layout
- Responsive design

---

## 📊 Sample Output

### Single Lookup Result
```
======================================================================
IP GEOLOCATION INFORMATION
======================================================================

📍 IP Address:     8.8.8.8
🌍 Country:        United States (US)
🏙️  City:           Mountain View
📫 Region:         California
📮 ZIP Code:       94043
🕐 Timezone:       America/Los_Angeles

🌐 ISP:            Google LLC
🏢 Organization:   Google Public DNS
🔢 AS Number:      AS15169 Google LLC

📐 Coordinates:
   Latitude:  37.4056
   Longitude: -122.0775

🗺️  Google Maps: https://www.google.com/maps?q=37.4056,-122.0775
🗺️  OpenStreetMap: https://www.openstreetmap.org/?mlat=37.4056&mlon=-122.0775&zoom=12

⏰ Lookup Time:    2026-02-13 14:30:45
======================================================================
```

### Statistics Output
```
======================================================================
STATISTICS DASHBOARD
======================================================================

📊 General Statistics:
   Total Lookups: 25
   Unique IPs: 15

🌍 Most Common Country:
   United States (12 lookups)

📍 Country Distribution:
----------------------------------------------------------------------
   United States         12 ( 48.0%) ████████████████████████
   United Kingdom         5 ( 20.0%) ██████████
   Germany                3 ( 12.0%) ██████
   France                 2 (  8.0%) ████
   Canada                 2 (  8.0%) ████
   Australia              1 (  4.0%) ██

======================================================================
```

---

## 🧪 Testing

### Safe Test IPs (Public DNS Servers)
```
8.8.8.8          - Google DNS
1.1.1.1          - Cloudflare DNS
208.67.222.222   - OpenDNS
9.9.9.9          - Quad9 DNS
```

### Test Cases

**Test 1: Single Lookup**
1. Enter 8.8.8.8
2. Click Lookup
3. Verify location: Mountain View, California, USA

**Test 2: Own IP**
1. Click "My IP" button
2. Verify your actual location appears
3. Check map link works

**Test 3: Batch Lookup**
1. Use provided sample_ips.txt
2. Start batch lookup
3. Verify all 9 IPs process successfully
4. Check table populated correctly

**Test 4: History**
1. Perform multiple lookups
2. Switch to History tab
3. Verify all lookups recorded
4. Test search functionality

**Test 5: Statistics**
1. Perform 10+ lookups from different countries
2. Go to Statistics tab
3. Click Refresh
4. Verify charts and percentages accurate

---

## 🐛 Troubleshooting

### Common Issues

**"No module named 'tkinter'"**
```bash
# Linux
sudo apt-get install python3-tk

# Mac (usually pre-installed)
brew install python-tk

# Windows (usually pre-installed)
# Reinstall Python with "tcl/tk" option checked
```

**"No module named 'requests'"**
```bash
pip install requests
```

**"Connection timeout" or "API Error"**
- Check internet connection
- Verify firewall not blocking requests
- API may be temporarily down (retry later)
- Rate limit reached (wait 1 minute)

**"Application not responding during batch lookup"**
- This is normal! Thread is working in background
- GUI updates after each IP
- Don't close application while processing

**History file locked/permission denied**
- Close other instances of the application
- Check file permissions on geolocation_history.json
- Try running with different permissions

---

## 📁 Project Structure

```
ip_geolocation_gui/
│
├── main.py                      # Main application (1,058 lines)
├── requirements.txt             # Python dependencies
├── sample_ips.txt              # Example IP list for batch
├── README.md                   # This file
│
└── geolocation_history.json    # Created automatically (history data)
```

---

## 🎓 Educational Value

### Concepts Demonstrated

**Networking:**
- IP addressing
- Geolocation technology
- DNS servers
- ISP identification

**Programming:**
- GUI development with Tkinter
- API integration
- Threading for responsiveness
- JSON data handling
- File I/O operations

**Software Design:**
- MVC-like architecture
- Separation of concerns
- Modular code structure
- Error handling
- User experience design

---

## 🔮 Future Enhancements

Potential improvements:
- [ ] IPv6 support
- [ ] Dark mode theme
- [ ] Custom map integration
- [ ] Database (SQLite) instead of JSON
- [ ] Email notifications
- [ ] Scheduled lookups
- [ ] Export to CSV/Excel
- [ ] IP address validation
- [ ] Reverse DNS lookup
- [ ] Network latency measurement

---

## ⚖️ Legal & Ethical Considerations

### ⚠️ IMPORTANT NOTICE

This tool is for **EDUCATIONAL PURPOSES ONLY**.

**Legal Use:**
✅ Looking up public information  
✅ Educational research  
✅ Network troubleshooting  
✅ Personal curiosity  

**Prohibited Use:**
❌ Stalking or harassment  
❌ Unauthorized surveillance  
❌ Privacy violations  
❌ Any illegal activity  

### Privacy Notes
- IP geolocation is approximate (city-level at best)
- VPNs/proxies show server location, not user location
- Data from public APIs, no special access
- Respect others' privacy

---

## 📝 For Your Coursework

### What to Include in Report

**1. Introduction**
- Project overview
- Objectives
- Technologies used

**2. Implementation**
- GUI design decisions
- API integration approach
- Data storage method
- Code structure

**3. Screenshots**
- All four tabs
- Lookup results
- Batch processing
- Statistics dashboard

**4. Testing**
- Test cases performed
- Results validation
- Error handling

**5. Discussion**
- Challenges faced
- Solutions implemented
- Limitations
- Future improvements

**6. Conclusion**
- Learning outcomes
- Skills developed

---

## 👨‍💻 Author

**Name:** [Your Name]  
**Student ID:** [Your ID]  
**Course:** [Course Name]  
**Institution:** [Your University]  
**Date:** February 2026  

---

## 📄 License

Educational use only. Not for commercial purposes.

---

## 🙏 Acknowledgments

- **ip-api.com** for free geolocation API
- **Python Software Foundation** for Tkinter
- **Requests library** maintainers

---

**Version:** 1.0  
**Last Updated:** February 13, 2026  
**Status:** ✅ Complete and Ready for Submission

---

## 📞 Support

For help:
1. Check troubleshooting section
2. Review code comments
3. Test with sample IPs
4. Consult your instructor

**Enjoy exploring IP geolocation!** 🌍
