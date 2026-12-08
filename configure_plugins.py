#!/usr/bin/env python3
"""
Comprehensive Plugin Configuration Script for Agent Zero
Configures all plugins for global use with intelligent activation rules.
"""

import json
import os
from pathlib import Path

class PluginConfigurator:
    def __init__(self):
        self.config = {}
        self.project_root = Path("/a0/usr/projects/vast")
        self.plugins_config_dir = self.project_root / ".a0proj" / "plugin_configs"
        self.plugins_config_dir.mkdir(parents=True, exist_ok=True)
        
    def configure_memory_plugin(self):
        """Configure the memory plugin for persistent memory across sessions"""
        config = {
            "enabled": True,
            "memory_recall_enabled": True,
            "memory_recall_delayed": False,
            "memory_recall_interval": 3,
            "memory_recall_history_len": 10000,
            "memory_recall_memories_max_search": 12,
            "memory_recall_solutions_max_search": 8,
            "memory_recall_memories_max_result": 5,
            "memory_recall_solutions_max_result": 3,
            "memory_recall_similarity_threshold": 0.7,
            "memory_recall_query_prep": False,
            "memory_recall_post_filter": False,
            "memory_memorize_enabled": True,
            "memory_memorize_consolidation": True,
            "memory_memorize_replace_threshold": 0.9,
            "project_memory_isolation": True,
            "agent_memory_subdir": "default",
            # Intelligent activation rules
            "activation_triggers": [
                "user_mentions_memory",
                "cross_session_context_needed", 
                "long_running_task",
                "learning_from_interaction",
                "pattern_recognition"
            ],
            "auto_save_triggers": [
                "important_decision_made",
                "user_preference_identified",
                "successful_workflow_completed",
                "error_pattern_detected"
            ]
        }
        self.config["_memory"] = config
        return config
    
    def configure_browser_plugin(self):
        """Configure browser plugin for web automation"""
        config = {
            "enabled": True,
            "runtime_backend": "container",
            "extension_paths": [],
            "default_homepage": "about:blank",
            "autofocus_active_page": True,
            "annotation_screenshots": False,
            "browser_tab_scope": "per_context",
            "max_open_tabs": 32,
            "evaluate_timeout_seconds": 30,
            "proxy_server": "",
            "proxy_bypass": "",
            "proxy_username": "",
            "proxy_password": "",
            "host_browser_privacy_policy": "allow",
            "host_browser_profile_mode": "existing",
            "host_browser_selection": "",
            "model_preset": "",
            "keyboard_layout": "",
            "keyboard_variant": "",
            # Intelligent activation rules
            "activation_triggers": [
                "web_search_needed",
                "url_provided",
                "browser_automation_requested",
                "website_analysis_needed",
                "form_filling_required",
                "screenshot_capture_requested"
            ]
        }
        self.config["_browser"] = config
        return config
    
    def configure_document_query_plugin(self):
        """Configure document query plugin for file analysis"""
        config = {
            "enabled": True,
            "fetch_timeout": 30,
            "fetch_retries": 3,
            "fetch_retry_backoff": 1.0,
            "per_document_timeout": 60,
            "gather_timeout": 120,
            "parser_concurrency": 1,
            "context_intro_chunks": 2,
            "chunk_size": 1000,
            "chunk_overlap": 100,
            "max_index_chunks": 1200,
            "search_threshold": 0.5,
            "search_limit": 100,
            "max_remote_bytes": 52428800,  # 50 MB
            "liteparse_enabled": True,
            "liteparse_ocr_enabled": True,
            "liteparse_ocr_language": "eng",
            "liteparse_ocr_server_url": "",
            "liteparse_tessdata_path": "",
            "liteparse_max_pages": 1000,
            "liteparse_target_pages": "",
            "liteparse_dpi": 150,
            "liteparse_preserve_very_small_text": False,
            "liteparse_output_format": "text",
            "liteparse_num_workers": 2,
            "liteparse_ocr_auto_disable": True,
            "liteparse_ocr_auto_disable_pages": 30,
            "liteparse_ocr_auto_sample_pages": 5,
            "pdf_ocr_fallback": True,
            "thread_offload": True,
            # Intelligent activation rules
            "activation_triggers": [
                "document_provided",
                "file_analysis_needed",
                "pdf_extraction_requested",
                "text_extraction_needed",
                "document_comparison_requested",
                "ocr_needed"
            ]
        }
        self.config["_document_query"] = config
        return config
    
    def configure_code_execution_plugin(self):
        """Configure code execution plugin for development tasks"""
        config = {
            "enabled": True,
            "ssh_enabled": "auto",
            "ssh_addr": "",
            "ssh_port": 55022,
            "ssh_user": "root",
            "ssh_pass": "",
            "code_exec_first_output_timeout": 30,
            "code_exec_between_output_timeout": 15,
            "code_exec_max_exec_timeout": 240,
            "code_exec_dialog_timeout": 5,
            "output_first_output_timeout": 120,
            "output_between_output_timeout": 60,
            "output_max_exec_timeout": 600,
            "output_dialog_timeout": 5,
            "prompt_patterns": "(\(venv\)).+[$#] ?$\nroot@[^:]+:[^#]+# ?$\n[a-zA-Z0-9_.-]+@[^:]+:[^$#]+[$#] ?$\n\(?.*\)?\s*PS\s+[^>]+> ?$",
            "dialog_patterns": "Y/N\nyes/no\n:\s*$\n\?\s*$",
            # Intelligent activation rules
            "activation_triggers": [
                "code_generation_requested",
                "terminal_command_needed",
                "script_execution_required",
                "debugging_needed",
                "testing_requested",
                "file_manipulation_needed"
            ]
        }
        self.config["_code_execution"] = config
        return config
    
    def configure_commands_plugin(self):
        """Configure commands plugin for custom slash commands"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "custom_command_requested",
                "workflow_automation_needed",
                "reusable_command_needed"
            ]
        }
        self.config["_commands"] = config
        return config
    
    def configure_error_retry_plugin(self):
        """Configure error retry plugin for robust error handling"""
        config = {
            "enabled": True,
            "retries": 3,
            "try_clear_embeds": True,
            # Intelligent activation rules
            "activation_triggers": [
                "api_call_failed",
                "network_error_detected",
                "temporary_failure_detected",
                "rate_limit_hit"
            ]
        }
        self.config["_error_retry"] = config
        return config
    
    def configure_notify_user_plugin(self):
        """Configure notify user plugin for proactive notifications"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "long_running_task_started",
                "important_milestone_reached",
                "error_occurred",
                "user_attention_needed",
                "task_completed"
            ]
        }
        self.config["_notify_user"] = config
        return config
    
    def configure_text_editor_plugin(self):
        """Configure text editor plugin for file editing"""
        config = {
            "enabled": True,
            "max_line_tokens": 500,
            "default_line_count": 200,
            "max_total_read_tokens": 6000,
            # Intelligent activation rules
            "activation_triggers": [
                "file_editing_needed",
                "code_modification_requested",
                "text_file_provided",
                "configuration_editing_needed"
            ]
        }
        self.config["_text_editor"] = config
        return config
    
    def configure_time_travel_plugin(self):
        """Configure time travel plugin for backup and recovery"""
        config = {
            "enabled": True,
            "retention_enabled": True,
            "retention_sweep_interval_hours": 6,
            "retention_max_age_days": 0,  # 0 = keep workspace history forever
            "retention_orphan_grace_hours": 24,
            "retention_stale_lock_minutes": 30,
            # Intelligent activation rules
            "activation_triggers": [
                "backup_needed",
                "recovery_requested",
                "history_inspection_needed",
                "version_comparison_needed"
            ]
        }
        self.config["_time_travel"] = config
        return config
    
    def configure_wait_plugin(self):
        """Configure wait plugin for execution control"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "delay_needed",
                "scheduled_execution_required",
                "rate_limiting_needed",
                "timing_control_requested"
            ]
        }
        self.config["_wait"] = config
        return config
    
    def configure_behavior_adjustment_plugin(self):
        """Configure behavior adjustment plugin for custom rules"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "custom_behavior_requested",
                "personality_adjustment_needed",
                "response_style_change_requested"
            ]
        }
        self.config["_behavior_adjustment"] = config
        return config
    
    def configure_infection_check_plugin(self):
        """Configure infection check plugin for security"""
        config = {
            "enabled": True,
            "mode": "thoughts",
            "model": "utility",
            "max_clarifications": 3,
            "history_size": 25,
            # Intelligent activation rules
            "activation_triggers": [
                "suspicious_content_detected",
                "injection_attempt_detected",
                "security_validation_needed"
            ]
        }
        self.config["_infection_check"] = config
        return config
    
    def configure_whisper_stt_plugin(self):
        """Configure whisper STT plugin for voice input"""
        config = {
            "enabled": True,
            "model_size": "base",  # Options: tiny, base, small, medium, large
            "language": "en",
            "message_mode": "send",
            "silence_threshold": 0.3,
            "silence_duration": 1000,
            "waiting_timeout": 2000,
            # Intelligent activation rules
            "activation_triggers": [
                "voice_input_received",
                "audio_transcription_needed",
                "speech_recognition_requested"
            ]
        }
        self.config["_whisper_stt"] = config
        return config
    
    def configure_kokoro_tts_plugin(self):
        """Configure Kokoro TTS plugin for voice output"""
        config = {
            "enabled": True,
            "voice": "paradee",
            "voice_weights": {},
            "speed": 1.1,
            # Intelligent activation rules
            "activation_triggers": [
                "voice_output_requested",
                "text_to_speech_needed",
                "audio_response_requested"
            ]
        }
        self.config["_kokoro_tts"] = config
        return config
    
    def configure_oauth_plugin(self):
        """Configure OAuth plugin for external service connections"""
        config = {
            "enabled": True,
            "codex": {
                "enabled": True,
                "auth_file_path": "",
                "issuer": "https://auth.openai.com",
                "token_url": "https://auth.openai.com/oauth/token",
                "client_id": "app_EMoamEEZ73f0CkXaXp7hrann",
                "scopes": [
                    "openid",
                    "profile", 
                    "email",
                    "offline_access",
                    "api.connectors.read",
                    "api.connectors.invoke"
                ],
                "open_browser_from_server": False,
                "forced_workspace_id": "",
                "codex_version": "0.166.0",
                "models": [],
                "request_timeout_seconds": 120,
                "reasoning_effort": "high",
                "reasoning_summary": "auto",
                "text_verbosity": "medium",
                "require_proxy_token": False,
                "proxy_token": ""
            },
            "github_copilot": {
                "enabled": True,
                "enterprise_domain": ""
            },
            "gemini_api": {
                "enabled": True,
                "client_id": "",
                "client_secret": "",
                "quota_project_id": "",
                "scopes": [
                    "openid",
                    "email",
                    "profile",
                    "https://www.googleapis.com/auth/cloud-platform",
                    "https://www.googleapis.com/auth/generative-language.retriever"
                ]
            },
            "xai_grok": {
                "enabled": True
            }
        }
        self.config["_oauth"] = config
        return config
    
    def configure_a0_connector_plugin(self):
        """Configure A0 connector plugin for HTTP/ws integration"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "http_integration_needed",
                "websocket_connection_requested",
                "api_integration_needed"
            ]
        }
        self.config["_a0_connector"] = config
        return config
    
    def configure_a2a_chat_plugin(self):
        """Configure A2A chat plugin for remote agent communication"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "remote_agent_communication_needed",
                "external_agent_requested",
                "distributed_agent_coordination_needed"
            ]
        }
        self.config["_a2a_chat"] = config
        return config
    
    def configure_sidebar_folders_plugin(self):
        """Configure sidebar folders plugin for UI organization"""
        config = {
            "enabled": True,
            "folder_view": True,
            "sort_by": "created",
            "project_filter": "*",
            "status_filter": "all",
            "activity_filter": "all",
            "search_mode": "standard"
        }
        self.config["_sidebar_folders"] = config
        return config
    
    def configure_migrate_agents_plugin(self):
        """Configure migrate agents plugin for agent import"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "agent_migration_requested",
                "external_agent_import_needed",
                "agent_consolidation_needed"
            ]
        }
        self.config["_migrate_agents"] = config
        return config
    
    def configure_desktop_plugin(self):
        """Configure desktop plugin for Linux desktop access"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "desktop_access_needed",
                "gui_automation_requested",
                "visual_desktop_interaction_needed"
            ]
        }
        self.config["_desktop"] = config
        return config
    
    def configure_office_plugin(self):
        """Configure office plugin for LibreOffice integration"""
        config = {
            "enabled": True,
            # Intelligent activation rules
            "activation_triggers": [
                "office_document_processing_needed",
                "spreadsheet_editing_requested",
                "presentation_creation_needed",
                "document_conversion_needed"
            ]
        }
        self.config["_office"] = config
        return config
    
    def configure_telegram_integration_plugin(self):
        """Configure Telegram integration plugin"""
        config = {
            "enabled": False,  # Disabled by default - requires bot token
            "bots": [],
            # Configuration template for when user provides credentials
            "configuration_template": {
                "name": "my_bot",
                "enabled": False,
                "notify_messages": False,
                "token": "",
                "mode": "polling",
                "webhook_url": "",
                "webhook_secret": "",
                "allowed_users": [],
                "admin_users": [],
                "group_mode": "mention",
                "welcome_enabled": False,
                "welcome_message": "",
                "user_projects": {},
                "default_project": "",
                "attachment_max_age_hours": 0,
                "agent_instructions": ""
            }
        }
        self.config["_telegram_integration"] = config
        return config
    
    def configure_whatsapp_integration_plugin(self):
        """Configure WhatsApp integration plugin"""
        config = {
            "enabled": False,  # Disabled by default - requires phone number setup
            "mode": "self-chat",
            "bridge_port": 3100,
            "poll_interval_seconds": 3,
            "allow_group": False,
            "allowed_numbers": [],
            "admin_numbers": [],
            "project": "",
            "agent_instructions": ""
        }
        self.config["_whatsapp_integration"] = config
        return config
    
    def save_configuration(self):
        """Save the complete plugin configuration"""
        # Save individual plugin configs
        for plugin_name, config in self.config.items():
            config_file = self.plugins_config_dir / f"{plugin_name}.json"
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"✅ Configured {plugin_name}")
        
        # Save master configuration
        master_config = {
            "version": "1.0.0",
            "description": "Global plugin configuration for automatic and intelligent use",
            "configured_at": "2026-11-19T02:40:00Z",
            "plugins": self.config
        }
        
        master_file = self.plugins_config_dir / "master_config.json"
        with open(master_file, 'w') as f:
            json.dump(master_config, f, indent=2)
        
        print(f"\n🎉 Plugin configuration completed!")
        print(f"📁 Configuration saved to: {self.plugins_config_dir}")
        print(f"🔌 Total plugins configured: {len(self.config)}")
        
        return master_config
    
    def generate_activation_rules(self):
        """Generate intelligent activation rules document"""
        rules = {
            "_memory": {
                "description": "Persistent memory across sessions",
                "auto_activate_when": [
                    "User mentions remembering something",
                    "Cross-session context is needed",
                    "Long-running task requires state tracking",
                    "Learning from user interactions"
                ],
                "priority": "high"
            },
            "_browser": {
                "description": "Web browsing and automation",
                "auto_activate_when": [
                    "Web search is needed",
                    "URL is provided by user",
                    "Website analysis is requested",
                    "Form filling is required",
                    "Screenshot capture is requested"
                ],
                "priority": "high"
            },
            "_document_query": {
                "description": "Document analysis and Q&A",
                "auto_activate_when": [
                    "Document is provided",
                    "File analysis is needed",
                    "PDF extraction is requested",
                    "Text extraction is needed"
                ],
                "priority": "high"
            },
            "_code_execution": {
                "description": "Code execution and development",
                "auto_activate_when": [
                    "Code generation is requested",
                    "Terminal command is needed",
                    "Script execution is required",
                    "Debugging is needed"
                ],
                "priority": "high"
            }
        }
        
        rules_file = self.plugins_config_dir / "activation_rules.json"
        with open(rules_file, 'w') as f:
            json.dump(rules, f, indent=2)
        
        print(f"📋 Activation rules saved to: {rules_file}")
        return rules

def main():
    """Main configuration function"""
    print("🔌 Starting comprehensive plugin configuration...")
    print("=" * 60)
    
    configurator = PluginConfigurator()
    
    # Phase 1: High-Priority Plugins
    print("\n📦 Phase 1: Configuring High-Priority Plugins...")
    configurator.configure_memory_plugin()
    configurator.configure_browser_plugin()
    configurator.configure_document_query_plugin()
    configurator.configure_code_execution_plugin()
    configurator.configure_commands_plugin()
    configurator.configure_error_retry_plugin()
    configurator.configure_notify_user_plugin()
    configurator.configure_text_editor_plugin()
    
    # Phase 2: Advanced Features
    print("\n⚡ Phase 2: Configuring Advanced Features...")
    configurator.configure_time_travel_plugin()
    configurator.configure_wait_plugin()
    configurator.configure_behavior_adjustment_plugin()
    configurator.configure_infection_check_plugin()
    configurator.configure_whisper_stt_plugin()
    configurator.configure_kokoro_tts_plugin()
    configurator.configure_sidebar_folders_plugin()
    
    # Phase 3: Integrations
    print("\n🔗 Phase 3: Configuring Integrations...")
    configurator.configure_oauth_plugin()
    configurator.configure_a0_connector_plugin()
    configurator.configure_a2a_chat_plugin()
    configurator.configure_migrate_agents_plugin()
    configurator.configure_desktop_plugin()
    configurator.configure_office_plugin()
    configurator.configure_telegram_integration_plugin()
    configurator.configure_whatsapp_integration_plugin()
    
    # Save configuration
    print("\n💾 Saving configuration...")
    configurator.save_configuration()
    
    # Generate activation rules
    print("\n📋 Generating activation rules...")
    configurator.generate_activation_rules()
    
    print("\n" + "=" * 60)
    print("🎉 PLUGIN CONFIGURATION COMPLETE!")
    print("=" * 60)
    print("\n📊 Summary:")
    print(f"  ✅ Total plugins configured: {len(configurator.config)}")
    print(f"  📁 Configuration directory: {configurator.plugins_config_dir}")
    print("  🌍 Scope: Global (all projects)")
    print("  🧠 Intelligence: Automatic activation rules enabled")
    
    return configurator.config

if __name__ == "__main__":
    main()
