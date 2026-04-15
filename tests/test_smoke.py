from pentestkit.cli import main


def test_recon_dry_run_single_target(tmp_path):
    rc = main(
        [
            "recon",
            "--target",
            "127.0.0.1",
            "--profile",
            "fast",
            "--dry-run",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert rc == 0


def test_recon_dry_run_targets_file(tmp_path):
    targets = tmp_path / "targets.txt"
    targets.write_text("127.0.0.1\nlocalhost\n", encoding="utf-8")

    rc = main(
        [
            "recon",
            "--targets-file",
            str(targets),
            "--dry-run",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert rc == 0
