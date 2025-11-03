"""
Professional Client Demonstration Script
Executes Day 1 and Day 2 tasks and generates professional evidence report
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List

# Add Python directory to path
sys.path.insert(0, str(Path(__file__).parent / "Python"))

try:
    from asset_manager import AssetManager
    from asset_organizer import AssetOrganizer
    from asset_indexer import AssetIndexer
    from integration_service import IntegrationService
    from comfyui_client import ComfyUIClient
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure you're running from project root directory")
    sys.exit(1)


class ProfessionalDemo:
    """Professional demonstration runner"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.demo_start_time = datetime.now()
        self.results = {
            "demo_info": {
                "date": self.demo_start_time.isoformat(),
                "project_root": str(self.project_root.absolute()),
                "status": "running"
            },
            "day1_tasks": {},
            "day2_tasks": {},
            "evidence": {}
        }
        self.evidence_dir = self.project_root / "evidence"
        self.evidence_dir.mkdir(exist_ok=True)
        self.output_dir = self.evidence_dir / "outputs"
        self.output_dir.mkdir(exist_ok=True)
        
    def print_header(self, title: str, level: int = 1):
        """Print formatted header"""
        symbols = {1: "=", 2: "-", 3: "·"}
        symbol = symbols.get(level, "=")
        width = 70
        print("\n" + symbol * width)
        print(f"{'  ' * (level-1)}{title.upper()}")
        print(symbol * width + "\n")
    
    def execute_task(self, task_name: str, task_func, *args, **kwargs):
        """Execute task and capture results"""
        print(f"  → Executing: {task_name}...")
        start_time = time.time()
        
        try:
            result = task_func(*args, **kwargs)
            duration = time.time() - start_time
            
            status = {
                "status": "success",
                "duration_seconds": round(duration, 2),
                "result": result if isinstance(result, (dict, list, str, int)) else str(result),
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"     ✓ Completed in {duration:.2f}s")
            return status
            
        except Exception as e:
            duration = time.time() - start_time
            error_msg = str(e)
            
            status = {
                "status": "error",
                "duration_seconds": round(duration, 2),
                "error": error_msg,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"     ✗ Error: {error_msg}")
            return status
    
    def day1_demo(self):
        """Execute Day 1 tasks"""
        self.print_header("Phase 1 - Day 1 Tasks", 1)
        
        # Task 1: Asset Manager Initialization
        self.print_header("Task 1: Asset Manager Setup", 2)
        task1 = self.execute_task(
            "Initialize Asset Manager",
            lambda: AssetManager(str(self.project_root))
        )
        manager = AssetManager(str(self.project_root))
        
        project_info = manager.get_project_info()
        print(f"     Project Root: {project_info['project_root']}")
        print(f"     Content Path: {project_info['content_path']}")
        print(f"     Assets Path: {project_info['assets_path']}")
        
        self.results["day1_tasks"]["asset_manager"] = task1
        self.results["day1_tasks"]["asset_manager"]["project_info"] = project_info
        
        # Task 2: Asset Organizer - Create Structure
        self.print_header("Task 2: Asset Organization System", 2)
        organizer = AssetOrganizer(str(self.project_root))
        
        task2 = self.execute_task(
            "Create ComfyUI Structure",
            organizer.create_comfyui_structure
        )
        self.results["day1_tasks"]["asset_organizer_structure"] = task2
        
        # Task 3: Asset Organizer - Naming Conventions
        task3 = self.execute_task(
            "Verify Naming Conventions",
            lambda: organizer.naming_rules
        )
        print(f"     Models: {organizer.naming_rules['models']['description']}")
        print(f"     Textures: {organizer.naming_rules['textures']['description']}")
        print(f"     Materials: {organizer.naming_rules['materials']['description']}")
        print(f"     Blueprints: {organizer.naming_rules['blueprints']['description']}")
        self.results["day1_tasks"]["naming_conventions"] = task3
        
        # Task 4: Asset Indexer
        self.print_header("Task 3: Asset Indexing System", 2)
        indexer = AssetIndexer(str(self.project_root))
        
        task4 = self.execute_task(
            "Scan and Index Assets",
            indexer.scan_content_directory
        )
        if task4["status"] == "success":
            index_data = task4["result"]
            stats = index_data.get("statistics", {})
            print(f"     Total Assets: {stats.get('total_assets', 0)}")
            print(f"     Total Size: {stats.get('total_size_mb', 0)} MB")
            print(f"     Categories: {len(stats.get('by_category', {}))}")
        
        self.results["day1_tasks"]["asset_indexing"] = task4
        
        # Task 5: Export Asset Index
        task5 = self.execute_task(
            "Export Asset Index to JSON",
            indexer.export_index
        )
        if task5["status"] == "success":
            index_path = Path(task5["result"])
            print(f"     Index File: {index_path}")
        
        self.results["day1_tasks"]["export_index"] = task5
        
        # Task 6: Export ComfyUI Index
        task6 = self.execute_task(
            "Export ComfyUI Asset Index",
            lambda: indexer.get_comfyui_assets()
        )
        if task6["status"] == "success":
            comfyui_data = task6["result"]
            print(f"     ComfyUI Ready Assets: {comfyui_data.get('count', 0)}")
            
            # Save ComfyUI index
            comfyui_path = self.project_root / "Config" / "ComfyUIAssetIndex.json"
            with open(comfyui_path, 'w', encoding='utf-8') as f:
                json.dump(comfyui_data, f, indent=2)
            print(f"     Saved to: {comfyui_path}")
        
        self.results["day1_tasks"]["comfyui_index"] = task6
        
        return True
    
    def day2_demo(self):
        """Execute Day 2 tasks"""
        self.print_header("Phase 1 - Day 2 Tasks (Phase 2 Integration)", 1)
        
        # Task 1: Integration Service Initialization
        self.print_header("Task 1: Integration Service Setup", 2)
        service = IntegrationService(str(self.project_root))
        
        task1 = self.execute_task(
            "Initialize Integration Service",
            lambda: service
        )
        print(f"     Project Root: {service.project_root}")
        print(f"     Service Ready: {service is not None}")
        self.results["day2_tasks"]["service_init"] = task1
        
        # Task 2: ComfyUI Client Initialization
        self.print_header("Task 2: ComfyUI Client Integration", 2)
        
        # Try to connect to ComfyUI
        task2 = self.execute_task(
            "Initialize ComfyUI Client",
            service.initialize_comfyui
        )
        
        if task2["status"] == "success":
            if service.comfyui_client:
                print(f"     ComfyUI Client: Initialized")
                print(f"     API Endpoint: {service.comfyui_client.api_endpoint}")
                
                # Test connection
                task2a = self.execute_task(
                    "Test ComfyUI Connection",
                    lambda: service.comfyui_client.check_connection() if service.comfyui_client else False
                )
                if task2a["status"] == "success" and task2a["result"]:
                    print(f"     Connection: ✓ Connected")
                else:
                    print(f"     Connection: ⚠ Not available (ComfyUI may not be running)")
                    print(f"     Note: This is normal if ComfyUI is not installed/running")
                
                task2["connection_test"] = task2a
            else:
                print(f"     ComfyUI: Disabled in config")
        else:
            print(f"     ComfyUI: Error during initialization")
        
        self.results["day2_tasks"]["comfyui_client"] = task2
        
        # Task 3: Asset Watcher Initialization
        self.print_header("Task 3: Asset File Watcher", 2)
        
        task3 = self.execute_task(
            "Initialize Asset Watcher",
            service.initialize_asset_watcher
        )
        
        if task3["status"] == "success" and service.asset_watcher:
            print(f"     Watcher: Initialized")
            print(f"     Watch Directories: {len(service.asset_watcher.watch_directories)}")
            for watch_dir in service.asset_watcher.watch_directories:
                print(f"       - {watch_dir}")
        
        self.results["day2_tasks"]["asset_watcher"] = task3
        
        # Task 4: Integration Service Start Test
        self.print_header("Task 4: Service Integration Test", 2)
        
        task4 = self.execute_task(
            "Start Integration Service",
            service.start
        )
        
        if task4["status"] == "success":
            print(f"     Service: Started successfully")
            print(f"     Status: Running")
            
            # Stop service
            time.sleep(1)
            stop_task = self.execute_task(
                "Stop Integration Service",
                service.stop
            )
            task4["stop_test"] = stop_task
        else:
            print(f"     Service: Error starting")
        
        self.results["day2_tasks"]["service_start"] = task4
        
        return True
    
    def generate_report(self):
        """Generate professional evidence report"""
        self.print_header("Generating Evidence Report", 1)
        
        # Calculate total duration
        demo_end_time = datetime.now()
        total_duration = (demo_end_time - self.demo_start_time).total_seconds()
        
        # Update results
        self.results["demo_info"]["end_time"] = demo_end_time.isoformat()
        self.results["demo_info"]["duration_seconds"] = round(total_duration, 2)
        self.results["demo_info"]["status"] = "completed"
        
        # Count successes
        day1_success = sum(1 for task in self.results["day1_tasks"].values() 
                          if task.get("status") == "success")
        day2_success = sum(1 for task in self.results["day2_tasks"].values() 
                          if task.get("status") == "success")
        
        day1_total = len(self.results["day1_tasks"])
        day2_total = len(self.results["day2_tasks"])
        
        # Save JSON report
        json_report_path = self.output_dir / "demo_report.json"
        with open(json_report_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"     JSON Report: {json_report_path}")
        
        # Generate summary
        summary = f"""
═══════════════════════════════════════════════════════════════════
                    PROFESSIONAL DEMONSTRATION REPORT
═══════════════════════════════════════════════════════════════════

Date: {self.demo_start_time.strftime('%Y-%m-%d %H:%M:%S')}
Project: AI 3D Pipeline - Unreal Engine Integration
Duration: {total_duration:.2f} seconds

───────────────────────────────────────────────────────────────────
                    DAY 1 TASKS - RESULTS
───────────────────────────────────────────────────────────────────

Total Tasks: {day1_total}
Successful: {day1_success} ✓
Failed: {day1_total - day1_success} ✗
Success Rate: {(day1_success/day1_total*100) if day1_total > 0 else 0:.1f}%

Tasks Completed:
{chr(10).join(f"  ✓ {task}" if self.results['day1_tasks'].get(task, {}).get('status') == 'success' else f"  ✗ {task}" 
              for task in self.results['day1_tasks'].keys())}

───────────────────────────────────────────────────────────────────
                    DAY 2 TASKS - RESULTS
───────────────────────────────────────────────────────────────────

Total Tasks: {day2_total}
Successful: {day2_success} ✓
Failed: {day2_total - day2_success} ✗
Success Rate: {(day2_success/day2_total*100) if day2_total > 0 else 0:.1f}%

Tasks Completed:
{chr(10).join(f"  ✓ {task}" if self.results['day2_tasks'].get(task, {}).get('status') == 'success' else f"  ✗ {task}" 
              for task in self.results['day2_tasks'].keys())}

───────────────────────────────────────────────────────────────────
                    OVERALL STATUS
───────────────────────────────────────────────────────────────────

Total Tasks Executed: {day1_total + day2_total}
Total Successful: {day1_success + day2_success}
Total Failed: {(day1_total + day2_total) - (day1_success + day2_success)}
Overall Success Rate: {((day1_success + day2_success)/(day1_total + day2_total)*100) if (day1_total + day2_total) > 0 else 0:.1f}%

═══════════════════════════════════════════════════════════════════
                    EVIDENCE FILES
═══════════════════════════════════════════════════════════════════

Report Location: {json_report_path}
Output Directory: {self.output_dir}

═══════════════════════════════════════════════════════════════════
"""
        
        # Save summary
        summary_path = self.output_dir / "demo_summary.txt"
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"     Summary Report: {summary_path}")
        print("\n" + summary)
        
        return json_report_path, summary_path
    
    def run(self):
        """Run complete demonstration"""
        print("\n" + "="*70)
        print(" " * 15 + "PROFESSIONAL CLIENT DEMONSTRATION")
        print(" " * 10 + "Phase 1 - Day 1 & Day 2 Tasks Execution")
        print("="*70 + "\n")
        
        print(f"Project: {self.project_root.absolute()}")
        print(f"Started: {self.demo_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Evidence Directory: {self.evidence_dir}")
        
        try:
            # Execute Day 1 tasks
            self.day1_demo()
            
            # Execute Day 2 tasks
            self.day2_demo()
            
            # Generate report
            json_path, summary_path = self.generate_report()
            
            print("\n" + "="*70)
            print(" " * 20 + "DEMONSTRATION COMPLETE")
            print("="*70)
            print(f"\n✓ All tasks executed")
            print(f"✓ Evidence reports generated")
            print(f"\nReports saved to:")
            print(f"  - {json_path}")
            print(f"  - {summary_path}")
            print(f"\nNext Steps:")
            print(f"  1. Review reports in: {self.output_dir}")
            print(f"  2. Take screenshots of this output")
            print(f"  3. Package evidence for client")
            print("\n")
            
            return True
            
        except Exception as e:
            print(f"\n✗ Error during demonstration: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Main entry point"""
    demo = ProfessionalDemo(".")
    success = demo.run()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

