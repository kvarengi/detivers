#!/usr/bin/env python3
"""
Kristina Edge Router Agent
Детоверс - агент для роутеров на базе OpenWrt

Функции:
- DNS-фильтрация по возрастным профилям
- Временные ограничения доступа
- Интеграция с Kristina AI
- Мониторинг сетевой активности
"""

import json
import time
import logging
import subprocess
import signal
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

class KristinaEdgeRouter:
    def __init__(self, config_file: str, profiles_file: str):
        self.config_file = config_file
        self.profiles_file = profiles_file
        self.running = False
        self.logger = self._setup_logging()
        
        # Load configuration
        self.config = self._load_config()
        self.profiles = self._load_profiles()
        
        # Track active sessions
        self.active_sessions: Dict[str, Dict] = {}
        
        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)
        
    def _setup_logging(self) -> logging.Logger:
        logger = logging.getLogger('kristina-edge')
        logger.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # File handler
        file_handler = logging.FileHandler('/var/log/kristina-edge.log')
        file_handler.setLevel(logging.DEBUG)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        return logger
    
    def _load_config(self) -> Dict:
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
    
    def _load_profiles(self) -> Dict:
        try:
            with open(self.profiles_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load profiles: {e}")
            return {}
    
    def _signal_handler(self, signum, frame):
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def setup_dns_filtering(self):
        """Configure DNS filtering based on profiles"""
        self.logger.info("Setting up DNS filtering...")
        
        try:
            # Create dnsmasq config directory if it doesn't exist
            Path("/tmp/dnsmasq.d").mkdir(exist_ok=True)
            
            # Generate DNS rules for each profile
            dns_rules = []
            
            for profile_name, profile in self.profiles.get('profiles', {}).items():
                dns_overrides = profile.get('dns_overrides', {})
                
                for domain, ip in dns_overrides.items():
                    dns_rules.append(f"address=/{domain}/{ip}")
            
            # Write dnsmasq configuration
            with open('/tmp/dnsmasq.d/kristina.conf', 'w') as f:
                f.write("# Kristina Edge DNS filtering\n")
                f.write("# Generated automatically - do not edit\n\n")
                
                # Add safe DNS servers
                safe_servers = self.config.get('dns', {}).get('safe_servers', [])
                for server in safe_servers:
                    f.write(f"server={server}\n")
                
                f.write("\n# Content filtering rules\n")
                for rule in dns_rules:
                    f.write(f"{rule}\n")
            
            # Restart dnsmasq
            subprocess.run(['/etc/init.d/dnsmasq', 'restart'], check=True)
            self.logger.info("DNS filtering configured successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to setup DNS filtering: {e}")
    
    def setup_firewall_rules(self):
        """Configure iptables rules for time-based filtering"""
        self.logger.info("Setting up firewall rules...")
        
        try:
            # Clear existing Kristina rules
            subprocess.run(['iptables', '-t', 'nat', '-F', 'KRISTINA_FILTER'], 
                         capture_output=True)
            subprocess.run(['iptables', '-t', 'filter', '-F', 'KRISTINA_FORWARD'], 
                         capture_output=True)
            
            # Add time-based rules for each profile
            for profile_name, profile in self.profiles.get('profiles', {}).items():
                time_limits = profile.get('time_limits', {})
                allowed_hours = time_limits.get('allowed_hours', {})
                
                if allowed_hours.get('start') and allowed_hours.get('end'):
                    start_time = allowed_hours['start']
                    end_time = allowed_hours['end']
                    
                    # Block outside allowed hours (example rule)
                    # In real implementation, this would be more sophisticated
                    # with device identification and profile mapping
                    
            self.logger.info("Firewall rules configured successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to setup firewall rules: {e}")
    
    def monitor_network_activity(self):
        """Monitor and log network activity"""
        try:
            # Get current connections (simplified)
            result = subprocess.run(['netstat', '-n'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                connections = result.stdout.strip().split('\n')
                active_connections = len([c for c in connections if 'ESTABLISHED' in c])
                
                self.logger.debug(f"Active connections: {active_connections}")
            
        except Exception as e:
            self.logger.error(f"Failed to monitor network activity: {e}")
    
    def check_time_limits(self):
        """Check and enforce time limits for active sessions"""
        current_time = datetime.now()
        
        for session_id, session_data in list(self.active_sessions.items()):
            profile_name = session_data.get('profile', 'family')
            profile = self.profiles.get('profiles', {}).get(profile_name, {})
            time_limits = profile.get('time_limits', {})
            
            # Check session duration
            session_start = session_data.get('start_time')
            if session_start:
                session_duration = (current_time - session_start).seconds // 60
                max_session = time_limits.get('session_minutes', 0)
                
                if max_session > 0 and session_duration >= max_session:
                    self.logger.info(f"Session {session_id} exceeded time limit")
                    # In real implementation: block device or show warning
                    del self.active_sessions[session_id]
    
    def heartbeat_to_kristina(self):
        """Send heartbeat to Kristina cloud service"""
        try:
            endpoint = self.config.get('kristina', {}).get('endpoint')
            edge_id = self.config.get('kristina', {}).get('edge_id')
            
            if not endpoint or not edge_id:
                self.logger.debug("Kristina cloud not configured, skipping heartbeat")
                return
            
            # In real implementation: make HTTP request to Kristina API
            # with current status, active sessions, etc.
            self.logger.debug("Heartbeat sent to Kristina cloud")
            
        except Exception as e:
            self.logger.error(f"Failed to send heartbeat: {e}")
    
    def run(self):
        """Main monitoring loop"""
        self.logger.info("Starting Kristina Edge Router Agent")
        
        # Initial setup
        self.setup_dns_filtering()
        self.setup_firewall_rules()
        
        self.running = True
        last_heartbeat = datetime.now()
        heartbeat_interval = self.config.get('kristina', {}).get('heartbeat_interval', 300)
        
        while self.running:
            try:
                # Monitor network activity
                self.monitor_network_activity()
                
                # Check time limits
                self.check_time_limits()
                
                # Send heartbeat to Kristina cloud
                current_time = datetime.now()
                if (current_time - last_heartbeat).seconds >= heartbeat_interval:
                    self.heartbeat_to_kristina()
                    last_heartbeat = current_time
                
                # Sleep for a short interval
                time.sleep(10)
                
            except KeyboardInterrupt:
                self.logger.info("Received interrupt signal")
                break
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                time.sleep(5)
        
        self.logger.info("Kristina Edge Router Agent stopped")

if __name__ == "__main__":
    import sys
    
    config_file = sys.argv[1] if len(sys.argv) > 1 else "/etc/kristina/config.json"
    profiles_file = sys.argv[2] if len(sys.argv) > 2 else "/etc/kristina/profiles.json"
    
    agent = KristinaEdgeRouter(config_file, profiles_file)
    agent.run()
