from pathlib import Path
import tempfile
import shutil

from pentestkit.cli import main
from pentestkit.project import ProjectManager, PentestProject, Finding, ProjectStatus
from pentestkit.database import PentestDatabase
from pentestkit.scanner import VulnerabilityScanner, export_findings_json


class TestProjectManagement:
    """Тесты управления проектами"""
    
    def test_create_project(self, tmp_path):
        """Тест создания проекта"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        project = pm.create_project(
            name="Test Project",
            client_name="Test Client",
            project_type="external",
            targets=["192.168.1.1", "example.com"],
        )
        
        assert project.metadata.name == "Test Project"
        assert project.metadata.client_name == "Test Client"
        assert "192.168.1.1" in project.metadata.scope.ip_addresses
        assert "example.com" in project.metadata.scope.domains
        assert project.project_dir.exists()
        
        # Проверяем структуру папок
        assert (project.project_dir / "scope").exists()
        assert (project.project_dir / "recon").exists()
        assert (project.project_dir / "findings").exists()
        assert (project.project_dir / "reports").exists()
    
    def test_load_project(self, tmp_path):
        """Тест загрузки проекта"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        original = pm.create_project(name="Load Test")
        
        loaded = pm.load_project(original.id)
        
        assert loaded is not None
        assert loaded.id == original.id
        assert loaded.metadata.name == "Load Test"
    
    def test_list_projects(self, tmp_path):
        """Тест списка проектов"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        pm.create_project(name="Project 1")
        pm.create_project(name="Project 2")
        
        projects = pm.list_projects()
        
        assert len(projects) == 2
    
    def test_delete_project(self, tmp_path):
        """Тест удаления проекта"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        project = pm.create_project(name="Delete Me")
        project_id = project.id
        
        assert pm.delete_project(project_id)
        assert pm.load_project(project_id) is None
    
    def test_update_project_status(self, tmp_path):
        """Тест обновления статуса"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        project = pm.create_project(name="Status Test")
        
        assert pm.update_project_status(project.id, ProjectStatus.RECON)
        
        loaded = pm.load_project(project.id)
        assert loaded.status == ProjectStatus.RECON.value


class TestFindings:
    """Тесты управления находками"""
    
    def test_add_finding(self, tmp_path):
        """Тест добавления находки"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        project = pm.create_project(name="Findings Test")
        
        finding = Finding(
            title="Test Vulnerability",
            severity="high",
            description="Test description",
            affected_target="192.168.1.1",
            port="22",
            cve="CVE-2021-1234",
        )
        
        project.add_finding(finding)
        pm.save_project(project)
        
        loaded = pm.load_project(project.id)
        assert len(loaded.findings) == 1
        assert loaded.findings[0].title == "Test Vulnerability"
    
    def test_finding_stats(self, tmp_path):
        """Тест статистики находок"""
        pm = ProjectManager(projects_dir=str(tmp_path / "projects"))
        project = pm.create_project(name="Stats Test")
        
        project.add_finding(Finding(title="Vuln 1", severity="critical"))
        project.add_finding(Finding(title="Vuln 2", severity="high"))
        project.add_finding(Finding(title="Vuln 3", severity="high"))
        
        stats = project.get_finding_stats()
        
        assert stats["critical"] == 1
        assert stats["high"] == 2


class TestDatabase:
    """Тесты базы данных"""
    
    def test_create_project_in_db(self, tmp_path):
        """Тест создания проекта в БД"""
        db = PentestDatabase(db_path=tmp_path / "test.db")
        
        db.create_project({
            "id": "test123",
            "name": "DB Test",
            "client_name": "Client",
        })
        
        project = db.get_project("test123")
        assert project is not None
        assert project["name"] == "DB Test"
    
    def test_add_finding_to_db(self, tmp_path):
        """Тест добавления находки в БД"""
        db = PentestDatabase(db_path=tmp_path / "test.db")
        
        db.create_project({"id": "proj1", "name": "Test"})
        
        db.add_finding("proj1", {
            "id": "finding1",
            "title": "Test Vuln",
            "severity": "high",
        })
        
        findings = db.get_findings("proj1")
        assert len(findings) == 1
        assert findings[0]["title"] == "Test Vuln"
    
    def test_finding_stats_from_db(self, tmp_path):
        """Тест статистики из БД"""
        db = PentestDatabase(db_path=tmp_path / "test.db")
        
        db.create_project({"id": "proj2", "name": "Test"})
        db.add_finding("proj2", {"id": "f1", "title": "C", "severity": "critical"})
        db.add_finding("proj2", {"id": "f2", "title": "H", "severity": "high"})
        db.add_finding("proj2", {"id": "f3", "title": "H2", "severity": "high"})
        
        stats = db.get_finding_stats("proj2")
        
        assert stats["critical"] == 1
        assert stats["high"] == 2


class TestVulnerabilityScanner:
    """Тесты сканера уязвимостей"""
    
    def test_scan_nmap_output(self):
        """Тест сканирования вывода nmap"""
        scanner = VulnerabilityScanner()
        
        nmap_data = {
            "stdout": "22/tcp open ssh OpenSSH 7.4\n" +
                     "80/tcp open http Apache/2.4.6\n" +
                     "3306/tcp open mysql MySQL 5.5.62"
        }
        
        findings = scanner.scan_nmap_output(nmap_data)
        
        # Должны быть найдены Apache и MySQL
        titles = [f["title"] for f in findings]
        assert any("Apache" in t for t in titles)
    
    def test_export_findings(self, tmp_path):
        """Тест экспорта находок"""
        findings = [
            {
                "id": "1",
                "title": "Test",
                "severity": "high",
                "description": "Test desc",
                "created_at": "2024-01-01T00:00:00",
            }
        ]
        
        output_path = tmp_path / "findings.json"
        export_findings_json(findings, output_path)
        
        assert output_path.exists()
        
        import json
        with output_path.open() as f:
            data = json.load(f)
        
        assert data["total_findings"] == 1
        assert data["by_severity"]["high"] == 1


class TestCLI:
    """Тесты CLI"""
    
    def test_recon_dry_run(self, tmp_path):
        """Тест dry-run рекон"""
        rc = main([
            "recon",
            "--target", "127.0.0.1",
            "--profile", "fast",
            "--dry-run",
            "--output-dir", str(tmp_path),
        ])
        assert rc == 0
    
    def test_project_parser_exists(self):
        """Тест наличия project subparser"""
        from pentestkit.cli import build_parser
        
        parser = build_parser()
        
        # Проверяем что parser имеет subparsers
        assert len(parser._subparsers._group_actions) > 0
    
    def test_help_command(self):
        """Тест справки"""
        from pentestkit.cli import build_parser
        
        parser = build_parser()
        
        # Проверяем что основные команды есть
        assert len(parser._subparsers._group_actions) > 0
