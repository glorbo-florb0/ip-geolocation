#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import requests
import json
import csv
import webbrowser
import socket
import ipaddress
from datetime import datetime
import os
import threading

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Application configuration"""
    GEOLOCATION_API = "http://ip-api.com/json/"
    HISTORY_FILE    = "geolocation_history.json"
    APP_TITLE       = "IP Geolocation Lookup Tool"
    APP_VERSION     = "1.0"
    WINDOW_SIZE     = "960x720"

    # Common ports to scan
    COMMON_PORTS = {
        21:   "FTP",
        22:   "SSH",
        23:   "Telnet",
        25:   "SMTP",
        53:   "DNS",
        80:   "HTTP",
        110:  "POP3",
        143:  "IMAP",
        443:  "HTTPS",
        445:  "SMB",
        3306: "MySQL",
        3389: "RDP",
        5432: "PostgreSQL",
        6379: "Redis",
        8080: "HTTP-Alt",
        8443: "HTTPS-Alt",
    }

# ============================================================================
# IP VALIDATOR
# ============================================================================

class IPValidator:
    """Validates IP address format (IPv4 and IPv6)"""

    @staticmethod
    def is_valid(ip_string):
        try:
            ipaddress.ip_address(ip_string)
            return True
        except ValueError:
            return False

    @staticmethod
    def ip_version(ip_string):
        try:
            return ipaddress.ip_address(ip_string).version
        except ValueError:
            return None

    @staticmethod
    def is_private(ip_string):
        try:
            return ipaddress.ip_address(ip_string).is_private
        except ValueError:
            return False

# ============================================================================
# GEOLOCATION SERVICE
# ============================================================================

class GeolocationService:
    """Handles IP geolocation API requests"""

    def __init__(self):
        self.api_url = Config.GEOLOCATION_API

    def lookup_ip(self, ip_address=None):
        try:
            url    = self.api_url + (ip_address if ip_address else "")
            params = {
                'fields': 'status,message,country,countryCode,region,regionName,'
                          'city,zip,lat,lon,timezone,isp,org,as,query'
            }
            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return {
                        'ip':           data.get('query'),
                        'country':      data.get('country'),
                        'country_code': data.get('countryCode'),
                        'region':       data.get('regionName'),
                        'city':         data.get('city'),
                        'zip':          data.get('zip'),
                        'latitude':     data.get('lat'),
                        'longitude':    data.get('lon'),
                        'timezone':     data.get('timezone'),
                        'isp':          data.get('isp'),
                        'org':          data.get('org'),
                        'as_number':    data.get('as'),
                        'timestamp':    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'status':       'success'
                    }
                else:
                    return {'status': 'error', 'message': data.get('message', 'Unknown error')}
            else:
                return {'status': 'error', 'message': f'HTTP Error: {response.status_code}'}

        except requests.exceptions.Timeout:
            return {'status': 'error', 'message': 'Request timed out'}
        except requests.exceptions.ConnectionError:
            return {'status': 'error', 'message': 'Connection error'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

# ============================================================================
# REVERSE DNS SERVICE
# ============================================================================

class ReverseDNSService:
    """Resolves hostnames from IP addresses"""

    @staticmethod
    def lookup(ip_address):
        try:
            hostname, _, _ = socket.gethostbyaddr(ip_address)
            return hostname
        except socket.herror:
            return "No reverse DNS record found"
        except socket.gaierror:
            return "DNS resolution failed"
        except Exception as e:
            return f"Error: {e}"

# ============================================================================
# PORT SCANNER SERVICE
# ============================================================================

class PortScannerService:
    """Scans TCP ports on a target host"""

    def __init__(self, timeout=1.0):
        self.timeout = timeout

    def scan_port(self, host, port):
        try:
            with socket.create_connection((host, port), timeout=self.timeout):
                return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False

# ============================================================================
# HISTORY MANAGER
# ============================================================================

class HistoryManager:
    """Manages geolocation lookup history"""

    def __init__(self):
        self.history_file = Config.HISTORY_FILE
        self.history      = self._load_history()

    def _load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self):
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            print(f"Error saving history: {e}")

    def add_record(self, geo_data):
        if geo_data.get('status') == 'success':
            record = {
                'timestamp': geo_data.get('timestamp'),
                'ip':        geo_data.get('ip'),
                'country':   geo_data.get('country'),
                'city':      geo_data.get('city'),
                'isp':       geo_data.get('isp'),
                'latitude':  geo_data.get('latitude'),
                'longitude': geo_data.get('longitude')
            }
            self.history.append(record)
            self._save_history()

    def get_all_records(self):
        return self.history

    def search_by_ip(self, ip):
        return [r for r in self.history if r['ip'] == ip]

    def clear_history(self):
        self.history = []
        self._save_history()

    def export_to_json(self, filename):
        try:
            with open(filename, 'w') as f:
                json.dump(self.history, f, indent=2)
            return True
        except Exception:
            return False

    def export_to_csv(self, filename):
        try:
            if not self.history:
                return False
            fieldnames = ['timestamp', 'ip', 'country', 'city', 'isp', 'latitude', 'longitude']
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(self.history)
            return True
        except Exception:
            return False

    def get_statistics(self):
        if not self.history:
            return None

        stats = {
            'total_lookups': len(self.history),
            'unique_ips':    len(set(r['ip'] for r in self.history)),
            'countries':     {}
        }

        for record in self.history:
            country = record.get('country', 'Unknown')
            stats['countries'][country] = stats['countries'].get(country, 0) + 1

        if stats['countries']:
            most_common = max(stats['countries'].items(), key=lambda x: x[1])
            stats['most_common_country'] = most_common[0]
            stats['most_common_count']   = most_common[1]

        return stats

# ============================================================================
# GUI APPLICATION
# ============================================================================

class IPGeolocationApp:
    """Main GUI application"""

    def __init__(self, root):
        self.root = root
        self.root.title(Config.APP_TITLE)
        self.root.geometry(Config.WINDOW_SIZE)
        self.root.resizable(True, True)

        self.geo_service     = GeolocationService()
        self.history_manager = HistoryManager()
        self.rdns_service    = ReverseDNSService()
        self.port_scanner    = PortScannerService()
        self.validator       = IPValidator()

        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel',    font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Subtitle.TLabel', font=('Arial', 10),          foreground='#7f8c8d')
        style.configure('Info.TLabel',     font=('Arial', 9),            foreground='#34495e')
        style.configure('Primary.TButton', font=('Arial', 10, 'bold'))

    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.create_lookup_tab()
        self.create_batch_tab()
        self.create_port_scanner_tab()
        self.create_history_tab()
        self.create_statistics_tab()

    # ========================================================================
    # LOOKUP TAB
    # ========================================================================

    def create_lookup_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='IP Lookup')

        title_frame = ttk.Frame(tab)
        title_frame.pack(fill='x', padx=20, pady=20)
        ttk.Label(title_frame, text="IP Geolocation Lookup",     style='Title.TLabel').pack()
        ttk.Label(title_frame, text="Enter an IP address to get location information",
                 style='Subtitle.TLabel').pack()

        input_frame = ttk.Frame(tab)
        input_frame.pack(fill='x', padx=20, pady=10)

        ttk.Label(input_frame, text="IP Address:").grid(row=0, column=0, sticky='w', pady=5)

        self.ip_entry = ttk.Entry(input_frame, width=30, font=('Arial', 11))
        self.ip_entry.grid(row=0, column=1, padx=10, pady=5)
        self.ip_entry.insert(0, "8.8.8.8")

        self.validation_label = ttk.Label(input_frame, text="", font=('Arial', 9))
        self.validation_label.grid(row=0, column=3, padx=10)
        self.ip_entry.bind('<KeyRelease>', self._on_ip_entry_change)

        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=0, column=2, padx=5)

        ttk.Button(button_frame, text="Lookup",
                  command=self.perform_lookup, style='Primary.TButton').pack(side='left', padx=2)
        ttk.Button(button_frame, text="My IP",
                  command=self.lookup_my_ip).pack(side='left', padx=2)
        ttk.Button(button_frame, text="Reverse DNS",
                  command=self.perform_reverse_dns).pack(side='left', padx=2)
        ttk.Button(button_frame, text="Clear",
                  command=self.clear_lookup).pack(side='left', padx=2)

        results_frame = ttk.LabelFrame(tab, text="Results", padding=15)
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)

        self.results_text = scrolledtext.ScrolledText(
            results_frame, width=80, height=20, font=('Courier', 10), wrap=tk.WORD)
        self.results_text.pack(fill='both', expand=True)

        action_frame = ttk.Frame(tab)
        action_frame.pack(fill='x', padx=20, pady=10)

        ttk.Button(action_frame, text="Open in Google Maps",
                  command=self.open_google_maps).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Open in OpenStreetMap",
                  command=self.open_openstreetmap).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Save to History",
                  command=self.save_to_history).pack(side='left', padx=5)

        self.current_lookup = None

    def _on_ip_entry_change(self, event=None):
        value = self.ip_entry.get().strip()
        if not value:
            self.validation_label.config(text="", foreground='#7f8c8d')
            return
        if self.validator.is_valid(value):
            version = self.validator.ip_version(value)
            private = " (private)" if self.validator.is_private(value) else ""
            self.validation_label.config(
                text=f"Valid IPv{version}{private}", foreground='#27ae60')
        else:
            self.validation_label.config(text="Invalid IP format", foreground='#e74c3c')

    def perform_lookup(self):
        ip = self.ip_entry.get().strip()
        if not ip:
            messagebox.showwarning("Input Required", "Please enter an IP address")
            return
        if not self.validator.is_valid(ip):
            messagebox.showerror("Invalid IP", f"'{ip}' is not a valid IPv4 or IPv6 address.")
            return
        if self.validator.is_private(ip):
            messagebox.showwarning(
                "Private IP",
                f"'{ip}' is a private/reserved address and cannot be geolocated.")
            return

        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Looking up IP address...\n\n")
        self.root.update()

        def lookup_thread():
            result = self.geo_service.lookup_ip(ip)
            self.root.after(0, lambda: self.display_lookup_result(result))

        threading.Thread(target=lookup_thread, daemon=True).start()

    def lookup_my_ip(self):
        self.ip_entry.delete(0, tk.END)
        self.validation_label.config(text="")
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Looking up your IP address...\n\n")
        self.root.update()

        def lookup_thread():
            result = self.geo_service.lookup_ip(None)
            self.root.after(0, lambda: self.display_lookup_result(result))

        threading.Thread(target=lookup_thread, daemon=True).start()

    def perform_reverse_dns(self):
        ip = self.ip_entry.get().strip()
        if not ip:
            messagebox.showwarning("Input Required", "Please enter an IP address")
            return
        if not self.validator.is_valid(ip):
            messagebox.showerror("Invalid IP", f"'{ip}' is not a valid IPv4 or IPv6 address.")
            return

        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"Performing reverse DNS lookup for {ip}...\n\n")
        self.root.update()

        def rdns_thread():
            hostname = self.rdns_service.lookup(ip)
            self.root.after(0, lambda: self._display_rdns_result(ip, hostname))

        threading.Thread(target=rdns_thread, daemon=True).start()

    def _display_rdns_result(self, ip, hostname):
        self.results_text.delete(1.0, tk.END)
        output  = "=" * 70 + "\n"
        output += "REVERSE DNS LOOKUP\n"
        output += "=" * 70 + "\n\n"
        output += f"  IP Address : {ip}\n"
        output += f"  Hostname   : {hostname}\n\n"
        output += "=" * 70 + "\n"
        self.results_text.insert(tk.END, output)

    def display_lookup_result(self, result):
        self.results_text.delete(1.0, tk.END)

        if result.get('status') == 'error':
            self.results_text.insert(tk.END, f"Error: {result.get('message')}\n")
            self.current_lookup = None
            return

        self.current_lookup = result

        output  = "=" * 70 + "\n"
        output += "IP GEOLOCATION INFORMATION\n"
        output += "=" * 70 + "\n\n"
        output += f"  IP Address   : {result.get('ip', 'N/A')}\n"
        output += f"  Country      : {result.get('country', 'N/A')} ({result.get('country_code', 'N/A')})\n"
        output += f"  City         : {result.get('city', 'N/A')}\n"
        output += f"  Region       : {result.get('region', 'N/A')}\n"
        output += f"  ZIP Code     : {result.get('zip', 'N/A')}\n"
        output += f"  Timezone     : {result.get('timezone', 'N/A')}\n\n"
        output += f"  ISP          : {result.get('isp', 'N/A')}\n"
        output += f"  Organisation : {result.get('org', 'N/A')}\n"
        output += f"  AS Number    : {result.get('as_number', 'N/A')}\n\n"

        lat = result.get('latitude')
        lon = result.get('longitude')
        if lat and lon:
            output += f"  Coordinates:\n"
            output += f"    Latitude   : {lat}\n"
            output += f"    Longitude  : {lon}\n\n"
            output += f"  Google Maps    : https://www.google.com/maps?q={lat},{lon}\n"
            output += f"  OpenStreetMap  : https://www.openstreetmap.org/?mlat={lat}&mlon={lon}&zoom=12\n\n"

        output += f"  Lookup Time  : {result.get('timestamp', 'N/A')}\n"
        output += "=" * 70 + "\n"

        self.results_text.insert(tk.END, output)
        self.history_manager.add_record(result)

    def clear_lookup(self):
        self.ip_entry.delete(0, tk.END)
        self.validation_label.config(text="")
        self.results_text.delete(1.0, tk.END)
        self.current_lookup = None

    def open_google_maps(self):
        if not self.current_lookup:
            messagebox.showinfo("No Data", "Please perform a lookup first")
            return
        lat = self.current_lookup.get('latitude')
        lon = self.current_lookup.get('longitude')
        if lat and lon:
            webbrowser.open(f"https://www.google.com/maps?q={lat},{lon}")
        else:
            messagebox.showwarning("No Coordinates", "No coordinates available for this IP")

    def open_openstreetmap(self):
        if not self.current_lookup:
            messagebox.showinfo("No Data", "Please perform a lookup first")
            return
        lat = self.current_lookup.get('latitude')
        lon = self.current_lookup.get('longitude')
        if lat and lon:
            webbrowser.open(f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}&zoom=12")
        else:
            messagebox.showwarning("No Coordinates", "No coordinates available for this IP")

    def save_to_history(self):
        if self.current_lookup:
            self.history_manager.add_record(self.current_lookup)
            messagebox.showinfo("Saved", "Lookup saved to history")
        else:
            messagebox.showinfo("No Data", "Please perform a lookup first")

    # ========================================================================
    # BATCH TAB
    # ========================================================================

    def create_batch_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Batch Lookup')

        title_frame = ttk.Frame(tab)
        title_frame.pack(fill='x', padx=20, pady=20)
        ttk.Label(title_frame, text="Batch IP Lookup",              style='Title.TLabel').pack()
        ttk.Label(title_frame, text="Lookup multiple IP addresses from a file",
                 style='Subtitle.TLabel').pack()

        file_frame = ttk.Frame(tab)
        file_frame.pack(fill='x', padx=20, pady=10)

        ttk.Label(file_frame, text="IP List File:").grid(row=0, column=0, sticky='w')
        self.batch_file_entry = ttk.Entry(file_frame, width=50)
        self.batch_file_entry.grid(row=0, column=1, padx=10)
        ttk.Button(file_frame, text="Browse",
                  command=self.browse_file).grid(row=0, column=2, padx=5)
        ttk.Button(file_frame, text="Start Batch Lookup",
                  command=self.start_batch_lookup,
                  style='Primary.TButton').grid(row=0, column=3, padx=5)

        self.batch_progress = ttk.Progressbar(tab, mode='determinate')
        self.batch_progress.pack(fill='x', padx=20, pady=10)

        self.batch_status_label = ttk.Label(tab, text="Ready", style='Info.TLabel')
        self.batch_status_label.pack()

        results_frame = ttk.LabelFrame(tab, text="Batch Results", padding=15)
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)

        columns = ('IP', 'Country', 'City', 'ISP')
        self.batch_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=15)
        for col in columns:
            self.batch_tree.heading(col, text=col)
            self.batch_tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.batch_tree.yview)
        self.batch_tree.configure(yscrollcommand=scrollbar.set)
        self.batch_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        export_frame = ttk.Frame(tab)
        export_frame.pack(pady=10)
        ttk.Button(export_frame, text="Export to JSON",
                  command=self.export_batch_results_json).pack(side='left', padx=5)
        ttk.Button(export_frame, text="Export to CSV",
                  command=self.export_batch_results_csv).pack(side='left', padx=5)

        self.batch_results = []

    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select IP List File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if filename:
            self.batch_file_entry.delete(0, tk.END)
            self.batch_file_entry.insert(0, filename)

    def start_batch_lookup(self):
        filename = self.batch_file_entry.get().strip()
        if not filename or not os.path.exists(filename):
            messagebox.showerror("File Error", "Please select a valid file")
            return
        try:
            with open(filename, 'r') as f:
                raw_ips = [line.strip() for line in f
                           if line.strip() and not line.startswith('#')]
        except Exception as e:
            messagebox.showerror("Read Error", f"Error reading file: {e}")
            return

        ips     = [ip for ip in raw_ips if self.validator.is_valid(ip)]
        skipped = len(raw_ips) - len(ips)

        if not ips:
            messagebox.showwarning("Empty File", "No valid IP addresses found in file")
            return
        if skipped:
            messagebox.showinfo("Note", f"{skipped} invalid line(s) were skipped.")

        for item in self.batch_tree.get_children():
            self.batch_tree.delete(item)
        self.batch_results = []

        def batch_thread():
            total = len(ips)
            for i, ip in enumerate(ips):
                self.batch_progress['value'] = (i + 1) / total * 100
                self.batch_status_label.config(text=f"Processing {i+1}/{total}: {ip}")
                self.root.update()

                result = self.geo_service.lookup_ip(ip)
                self.batch_results.append(result)

                if result.get('status') == 'success':
                    self.batch_tree.insert('', 'end', values=(
                        result.get('ip',      'N/A'),
                        result.get('country', 'N/A'),
                        result.get('city',    'N/A'),
                        result.get('isp',     'N/A')
                    ))
                    self.history_manager.add_record(result)

            self.batch_status_label.config(text=f"Completed: {total} IPs processed")

        threading.Thread(target=batch_thread, daemon=True).start()

    def export_batch_results_json(self):
        if not self.batch_results:
            messagebox.showinfo("No Data", "No batch results to export")
            return
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(self.batch_results, f, indent=2)
                messagebox.showinfo("Success", f"Results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting: {e}")

    def export_batch_results_csv(self):
        if not self.batch_results:
            messagebox.showinfo("No Data", "No batch results to export")
            return
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if filename:
            try:
                fieldnames = ['ip', 'country', 'country_code', 'region', 'city',
                              'zip', 'latitude', 'longitude', 'timezone',
                              'isp', 'org', 'as_number', 'timestamp', 'status']
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                    writer.writeheader()
                    writer.writerows(self.batch_results)
                messagebox.showinfo("Success", f"Results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting: {e}")

    # ========================================================================
    # PORT SCANNER TAB
    # ========================================================================

    def create_port_scanner_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Port Scanner')

        title_frame = ttk.Frame(tab)
        title_frame.pack(fill='x', padx=20, pady=20)
        ttk.Label(title_frame, text="Port Scanner", style='Title.TLabel').pack()
        ttk.Label(title_frame,
                 text="Scan common TCP ports on a target IP address or hostname",
                 style='Subtitle.TLabel').pack()

        input_frame = ttk.Frame(tab)
        input_frame.pack(fill='x', padx=20, pady=10)

        ttk.Label(input_frame, text="Target IP / Host:").grid(row=0, column=0, sticky='w', pady=5)
        self.scan_target_entry = ttk.Entry(input_frame, width=30, font=('Arial', 11))
        self.scan_target_entry.grid(row=0, column=1, padx=10, pady=5)
        self.scan_target_entry.insert(0, "8.8.8.8")

        ttk.Label(input_frame, text="Timeout (s):").grid(row=0, column=2, sticky='w', padx=5)
        self.scan_timeout_var = tk.StringVar(value="1.0")
        ttk.Spinbox(input_frame, from_=0.1, to=10.0, increment=0.5,
                   textvariable=self.scan_timeout_var, width=6).grid(row=0, column=3, padx=5)

        ttk.Button(input_frame, text="Start Scan",
                  command=self.start_port_scan,
                  style='Primary.TButton').grid(row=0, column=4, padx=10)
        ttk.Button(input_frame, text="Stop",
                  command=self.stop_port_scan).grid(row=0, column=5, padx=5)

        self.scan_progress = ttk.Progressbar(tab, mode='determinate')
        self.scan_progress.pack(fill='x', padx=20, pady=5)

        self.scan_status_label = ttk.Label(tab, text="Ready", style='Info.TLabel')
        self.scan_status_label.pack()

        scan_results_frame = ttk.LabelFrame(tab, text="Scan Results", padding=15)
        scan_results_frame.pack(fill='both', expand=True, padx=20, pady=10)

        scan_columns = ('Port', 'Service', 'State')
        self.scan_tree = ttk.Treeview(scan_results_frame, columns=scan_columns,
                                      show='headings', height=16)
        self.scan_tree.heading('Port',    text='Port')
        self.scan_tree.heading('Service', text='Service')
        self.scan_tree.heading('State',   text='State')
        self.scan_tree.column('Port',    width=80,  anchor='center')
        self.scan_tree.column('Service', width=160, anchor='center')
        self.scan_tree.column('State',   width=100, anchor='center')

        scan_scrollbar = ttk.Scrollbar(scan_results_frame, orient='vertical',
                                       command=self.scan_tree.yview)
        self.scan_tree.configure(yscrollcommand=scan_scrollbar.set)
        self.scan_tree.pack(side='left', fill='both', expand=True)
        scan_scrollbar.pack(side='right', fill='y')

        ttk.Button(tab, text="Export Scan Results to CSV",
                  command=self.export_scan_results).pack(pady=8)

        self._scan_stop_flag = False
        self._scan_results   = []

    def start_port_scan(self):
        target = self.scan_target_entry.get().strip()
        if not target:
            messagebox.showwarning("Input Required", "Please enter a target IP or hostname")
            return
        try:
            timeout = float(self.scan_timeout_var.get())
            if timeout <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Timeout", "Timeout must be a positive number")
            return

        for item in self.scan_tree.get_children():
            self.scan_tree.delete(item)
        self._scan_results   = []
        self._scan_stop_flag = False
        self.scan_progress['value'] = 0
        self.port_scanner.timeout   = timeout

        def scan_thread():
            ports = list(Config.COMMON_PORTS.items())
            total = len(ports)

            for i, (port, service) in enumerate(ports):
                if self._scan_stop_flag:
                    self.root.after(0, lambda: self.scan_status_label.config(
                        text="Scan stopped by user"))
                    return

                is_open = self.port_scanner.scan_port(target, port)
                state   = 'OPEN' if is_open else 'CLOSED'
                row     = {'port': port, 'service': service, 'state': state}
                self._scan_results.append(row)

                tag      = 'open' if is_open else 'closed'
                progress = (i + 1) / total * 100

                self.root.after(0, lambda r=row, t=tag: self._add_scan_row(r, t))
                self.root.after(0, lambda p=progress: self._set_scan_progress(p))
                self.root.after(0, lambda i=i, tot=total, tgt=target:
                    self.scan_status_label.config(
                        text=f"Scanning {tgt}: port {i+1}/{tot}"))

            open_count = sum(1 for r in self._scan_results if r['state'] == 'OPEN')
            self.root.after(0, lambda: self.scan_status_label.config(
                text=f"Scan complete: {open_count} open port(s) found out of {total} checked"))

        threading.Thread(target=scan_thread, daemon=True).start()

    def _add_scan_row(self, row, tag):
        self.scan_tree.insert('', 'end',
            values=(row['port'], row['service'], row['state']),
            tags=(tag,))
        self.scan_tree.tag_configure('open',   foreground='#27ae60')
        self.scan_tree.tag_configure('closed', foreground='#95a5a6')

    def _set_scan_progress(self, value):
        self.scan_progress['value'] = value

    def stop_port_scan(self):
        self._scan_stop_flag = True

    def export_scan_results(self):
        if not self._scan_results:
            messagebox.showinfo("No Data", "No scan results to export")
            return
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=['port', 'service', 'state'])
                    writer.writeheader()
                    writer.writerows(self._scan_results)
                messagebox.showinfo("Success", f"Scan results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting: {e}")

    # ========================================================================
    # HISTORY TAB
    # ========================================================================

    def create_history_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='History')

        title_frame = ttk.Frame(tab)
        title_frame.pack(fill='x', padx=20, pady=20)
        ttk.Label(title_frame, text="Lookup History", style='Title.TLabel').pack()

        search_frame = ttk.Frame(tab)
        search_frame.pack(fill='x', padx=20, pady=10)

        ttk.Label(search_frame, text="Search IP:").pack(side='left', padx=5)
        self.history_search_entry = ttk.Entry(search_frame, width=30)
        self.history_search_entry.pack(side='left', padx=5)

        ttk.Button(search_frame, text="Search",       command=self.search_history).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Show All",     command=self.show_all_history).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Clear History",command=self.clear_history).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Export JSON",  command=self.export_history_json).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Export CSV",   command=self.export_history_csv).pack(side='left', padx=5)

        history_frame = ttk.LabelFrame(tab, text="History Records", padding=15)
        history_frame.pack(fill='both', expand=True, padx=20, pady=10)

        columns = ('Timestamp', 'IP', 'Country', 'City', 'ISP')
        self.history_tree = ttk.Treeview(history_frame, columns=columns,
                                         show='headings', height=20)
        self.history_tree.heading('Timestamp', text='Date/Time')
        self.history_tree.heading('IP',        text='IP Address')
        self.history_tree.heading('Country',   text='Country')
        self.history_tree.heading('City',      text='City')
        self.history_tree.heading('ISP',       text='ISP')
        self.history_tree.column('Timestamp', width=150)
        self.history_tree.column('IP',        width=120)
        self.history_tree.column('Country',   width=120)
        self.history_tree.column('City',      width=120)
        self.history_tree.column('ISP',       width=200)

        scrollbar = ttk.Scrollbar(history_frame, orient='vertical',
                                  command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        self.history_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.show_all_history()

    def show_all_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for record in reversed(self.history_manager.get_all_records()):
            self.history_tree.insert('', 'end', values=(
                record.get('timestamp', 'N/A'),
                record.get('ip',        'N/A'),
                record.get('country',   'N/A'),
                record.get('city',      'N/A'),
                record.get('isp',       'N/A')
            ))

    def search_history(self):
        ip = self.history_search_entry.get().strip()
        if not ip:
            messagebox.showwarning("Input Required", "Please enter an IP address to search")
            return
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        results = self.history_manager.search_by_ip(ip)
        if not results:
            messagebox.showinfo("No Results", f"No records found for IP: {ip}")
            return
        for record in reversed(results):
            self.history_tree.insert('', 'end', values=(
                record.get('timestamp', 'N/A'),
                record.get('ip',        'N/A'),
                record.get('country',   'N/A'),
                record.get('city',      'N/A'),
                record.get('isp',       'N/A')
            ))

    def clear_history(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all history?"):
            self.history_manager.clear_history()
            self.show_all_history()
            messagebox.showinfo("Success", "History cleared")

    def export_history_json(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if filename:
            if self.history_manager.export_to_json(filename):
                messagebox.showinfo("Success", f"History exported to {filename}")
            else:
                messagebox.showerror("Error", "Failed to export history")

    def export_history_csv(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if filename:
            if self.history_manager.export_to_csv(filename):
                messagebox.showinfo("Success", f"History exported to {filename}")
            else:
                messagebox.showerror("Error", "Failed to export history")

    # ========================================================================
    # STATISTICS TAB
    # ========================================================================

    def create_statistics_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Statistics')

        title_frame = ttk.Frame(tab)
        title_frame.pack(fill='x', padx=20, pady=20)
        ttk.Label(title_frame, text="Statistics Dashboard", style='Title.TLabel').pack()

        self.stats_text = scrolledtext.ScrolledText(
            tab, width=80, height=25, font=('Courier', 10), wrap=tk.WORD)
        self.stats_text.pack(fill='both', expand=True, padx=20, pady=10)

        ttk.Button(tab, text="Refresh Statistics",
                  command=self.refresh_statistics,
                  style='Primary.TButton').pack(pady=10)

        self.refresh_statistics()

    def refresh_statistics(self):
        self.stats_text.delete(1.0, tk.END)
        stats = self.history_manager.get_statistics()

        if not stats:
            self.stats_text.insert(
                tk.END,
                "No data available yet.\nPerform some IP lookups to see statistics.")
            return

        output  = "=" * 70 + "\n"
        output += "STATISTICS DASHBOARD\n"
        output += "=" * 70 + "\n\n"
        output += "General Statistics:\n"
        output += f"   Total Lookups : {stats['total_lookups']}\n"
        output += f"   Unique IPs    : {stats['unique_ips']}\n\n"

        if 'most_common_country' in stats:
            output += "Most Common Country:\n"
            output += (f"   {stats['most_common_country']} "
                       f"({stats['most_common_count']} lookups)\n\n")

        output += "Country Distribution (top 10):\n"
        output += "-" * 70 + "\n"

        sorted_countries = sorted(
            stats['countries'].items(), key=lambda x: x[1], reverse=True)

        for country, count in sorted_countries[:10]:
            percentage = count / stats['total_lookups'] * 100
            bar = "#" * int(percentage / 2)
            output += f"   {country:<20} {count:>4} ({percentage:>5.1f}%) {bar}\n"

        output += "\n" + "=" * 70 + "\n"
        self.stats_text.insert(tk.END, output)


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Application entry point"""
    root = tk.Tk()
    app  = IPGeolocationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
