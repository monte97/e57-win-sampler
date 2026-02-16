"""
Modulo core per il downsampling di point cloud E57.
Gestisce lettura, campionamento e salvataggio.
"""

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import open3d as o3d
import pye57
import laspy


# ── Modelli dati ──────────────────────────────────────────────────────

@dataclass
class ScanInfo:
    index: int
    point_count: int


@dataclass
class E57Report:
    file_path: str
    file_size_gb: float
    scan_count: int
    total_points: int
    scans: list[ScanInfo] = field(default_factory=list)
    has_color: bool = False
    has_intensity: bool = False
    estimated_max_ram_gb: float = 0.0


@dataclass
class DownsampleProgress:
    phase: str = ""
    scan_current: int = 0
    scan_total: int = 0
    chunk_current: int = 0
    chunk_total: int = 0
    points_original: int = 0
    points_result: int = 0
    message: str = ""
    finished: bool = False
    error: str = ""


# ── Utility ───────────────────────────────────────────────────────────

def _estimate_ram_per_point(has_color: bool, has_intensity: bool) -> int:
    ram = 24  # XYZ float64
    if has_color:
        ram += 24
    if has_intensity:
        ram += 8
    return ram * 2  # overhead Open3D


def _get_scan_fields(data: dict) -> dict:
    for key in ("cartesianX", "cartesianY", "cartesianZ"):
        if key not in data:
            raise ValueError(f"Campo obbligatorio mancante: {key}")
    return {
        "has_color": all(k in data for k in ("colorRed", "colorGreen", "colorBlue")),
        "has_intensity": "intensity" in data,
    }


def _scan_to_pointcloud(data: dict, fields: dict):
    points = np.column_stack([
        data["cartesianX"], data["cartesianY"], data["cartesianZ"],
    ])

    mask = ~np.isnan(points).any(axis=1) & ~(np.abs(points) < 1e-10).all(axis=1)
    points = points[mask]

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points)

    if fields["has_color"]:
        colors = np.column_stack([
            data["colorRed"], data["colorGreen"], data["colorBlue"],
        ])[mask]
        if colors.max() > 1.0:
            colors = colors / 255.0
        pcd.colors = o3d.utility.Vector3dVector(colors)

    intensity = data["intensity"][mask] if fields["has_intensity"] and "intensity" in data else None
    return pcd, intensity


def _downsample_pcd(pcd, intensity, voxel_size):
    if intensity is not None and len(intensity) > 0:
        pcd_down, _, idx_map = pcd.voxel_down_sample_and_trace(
            voxel_size=voxel_size,
            min_bound=pcd.get_min_bound() - voxel_size,
            max_bound=pcd.get_max_bound() + voxel_size,
        )
        intensity_down = []
        for indices in idx_map:
            valid = [i for i in indices if i < len(intensity)]
            intensity_down.append(np.mean(intensity[valid]) if valid else 0.0)
        intensity_down = np.array(intensity_down)
    else:
        pcd_down = pcd.voxel_down_sample(voxel_size=voxel_size)
        intensity_down = None
    return pcd_down, intensity_down


# ── Analisi ───────────────────────────────────────────────────────────

def analyze_e57(file_path: str) -> E57Report:
    """Analizza la struttura di un file E57 senza processarlo."""
    path = Path(file_path)
    file_size_gb = path.stat().st_size / (1024 ** 3)

    e57 = pye57.E57(str(path))
    scan_count = e57.scan_count
    scans = []
    total_points = 0

    for i in range(scan_count):
        header = e57.get_header(i)
        n = header.point_count
        total_points += n
        scans.append(ScanInfo(index=i, point_count=n))

    first_data = e57.read_scan(0, ignore_missing_fields=True)
    fields = _get_scan_fields(first_data)
    del first_data

    max_points = max(s.point_count for s in scans)
    ram_per_point = _estimate_ram_per_point(fields["has_color"], fields["has_intensity"])
    estimated_ram = (max_points * ram_per_point) / (1024 ** 3)

    return E57Report(
        file_path=str(path),
        file_size_gb=file_size_gb,
        scan_count=scan_count,
        total_points=total_points,
        scans=scans,
        has_color=fields["has_color"],
        has_intensity=fields["has_intensity"],
        estimated_max_ram_gb=estimated_ram,
    )


# ── Downsampling ──────────────────────────────────────────────────────

CHUNK_RAM_THRESHOLD_GB = 8.0
DEFAULT_CHUNK_SIZE = 5_000_000


def downsample_e57(
    input_path: str,
    output_path: str,
    voxel_size: float = 0.005,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    on_progress: Optional[Callable[[DownsampleProgress], None]] = None,
) -> DownsampleProgress:
    """
    Esegue il downsampling completo di un file E57.
    """
    progress = DownsampleProgress()

    def _update(msg: str = "", **kwargs):
        progress.message = msg
        for k, v in kwargs.items():
            setattr(progress, k, v)
        if on_progress:
            on_progress(progress)

    try:
        _update("Analisi del file in corso...", phase="analisi")
        report = analyze_e57(input_path)

        e57 = pye57.E57(input_path)
        ram_per_point = _estimate_ram_per_point(report.has_color, report.has_intensity)
        output_ext = Path(output_path).suffix.lower()

        all_points = []
        all_colors = []
        all_intensity = []
        total_original = 0
        total_downsampled = 0

        for scan_info in report.scans:
            i = scan_info.index
            n_points = scan_info.point_count
            total_original += n_points

            _update(
                f"Scan {i + 1}/{report.scan_count}: lettura {n_points:,} punti...",
                phase="scan",
                scan_current=i + 1,
                scan_total=report.scan_count,
            )

            scan_ram_gb = (n_points * ram_per_point) / (1024 ** 3)
            use_chunked = scan_ram_gb > CHUNK_RAM_THRESHOLD_GB

            if use_chunked:
                pts, cols, ints, n_valid = _process_scan_chunked(
                    e57, i, voxel_size, chunk_size, report,
                    lambda msg: _update(msg, phase="scan", scan_current=i + 1,
                                        scan_total=report.scan_count),
                )
            else:
                pts, cols, ints, n_valid = _process_scan_direct(e57, i, voxel_size)

            n_down = len(pts)
            total_downsampled += n_down
            ratio = (1 - n_down / max(n_valid, 1)) * 100

            all_points.append(pts)
            all_colors.append(cols)
            all_intensity.append(ints)

            _update(
                f"Scan {i + 1}: {n_points:,} → {n_down:,} punti (-{ratio:.1f}%)",
                points_original=total_original,
                points_result=total_downsampled,
            )

        _update("Salvataggio in corso...", phase="salvataggio")

        if output_ext in (".las", ".laz"):
            _save_to_las(output_path, all_points, all_colors, all_intensity)
        elif output_ext == ".e57":
            _save_to_e57(output_path, all_points, all_colors, all_intensity)

        output_size_gb = Path(output_path).stat().st_size / (1024 ** 3)
        total_ratio = (1 - total_downsampled / max(total_original, 1)) * 100

        _update(
            f"Completato! {total_original:,} → {total_downsampled:,} punti "
            f"(-{total_ratio:.1f}%), file: {output_size_gb:.2f} GB",
            phase="completato",
            finished=True,
            points_original=total_original,
            points_result=total_downsampled,
        )

    except Exception as e:
        progress.error = str(e)
        progress.message = f"Errore: {e}"
        progress.finished = True
        if on_progress:
            on_progress(progress)

    return progress


def _process_scan_direct(e57, scan_index, voxel_size):
    data = e57.read_scan(scan_index, ignore_missing_fields=True)
    fields = _get_scan_fields(data)
    pcd, intensity = _scan_to_pointcloud(data, fields)
    del data

    n_valid = len(pcd.points)
    pcd_down, int_down = _downsample_pcd(pcd, intensity, voxel_size)
    del pcd, intensity

    pts = np.asarray(pcd_down.points)
    cols = np.asarray(pcd_down.colors) if len(pcd_down.colors) > 0 else None
    return pts, cols, int_down, n_valid


def _process_scan_chunked(e57, scan_index, voxel_size, chunk_size, report, update_fn):
    has_color = report.has_color
    has_intensity = report.has_intensity

    # Determina i campi da leggere
    fields = ["cartesianX", "cartesianY", "cartesianZ"]
    if has_color:
        fields.extend(["colorRed", "colorGreen", "colorBlue"])
    if has_intensity:
        fields.append("intensity")

    # Crea buffer di dimensione chunk_size (non point_count)
    header = e57.get_header(scan_index)
    buffers = e57.make_buffers(fields, chunk_size)
    reader = header.points.reader(buffers)

    chunk_points, chunk_colors, chunk_intensity = [], [], []
    n_total = 0
    chunk_idx = 0

    while True:
        n_read = reader.read()
        if n_read == 0:
            break

        chunk_idx += 1
        update_fn(f"  Chunk {chunk_idx} ({n_read:,} punti letti)...")

        # Estrai i dati dal buffer (solo i primi n_read elementi)
        points = np.column_stack([
            buffers["cartesianX"][:n_read],
            buffers["cartesianY"][:n_read],
            buffers["cartesianZ"][:n_read],
        ])

        # Filtra NaN e punti all'origine
        mask = ~np.isnan(points).any(axis=1) & ~(np.abs(points) < 1e-10).all(axis=1)
        points = points[mask]
        n_total += len(points)

        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)

        if has_color:
            colors = np.column_stack([
                buffers["colorRed"][:n_read],
                buffers["colorGreen"][:n_read],
                buffers["colorBlue"][:n_read],
            ])[mask]
            if colors.max() > 1.0:
                colors = colors / 255.0
            pcd.colors = o3d.utility.Vector3dVector(colors)
            del colors

        c_int = buffers["intensity"][:n_read][mask] if has_intensity else None
        del points

        pcd_d, int_d = _downsample_pcd(pcd, c_int, voxel_size)

        chunk_points.append(np.asarray(pcd_d.points))
        if has_color and len(pcd_d.colors) > 0:
            chunk_colors.append(np.asarray(pcd_d.colors))
        if has_intensity and int_d is not None:
            chunk_intensity.append(int_d)
        del pcd, pcd_d, c_int, int_d

    reader.close()

    # Merge e secondo pass di deduplicazione
    update_fn("  Merge e deduplicazione...")
    merged = np.vstack(chunk_points)
    del chunk_points

    pcd_m = o3d.geometry.PointCloud()
    pcd_m.points = o3d.utility.Vector3dVector(merged)
    del merged

    if has_color and chunk_colors:
        pcd_m.colors = o3d.utility.Vector3dVector(np.vstack(chunk_colors))
        del chunk_colors

    m_int = np.concatenate(chunk_intensity) if has_intensity and chunk_intensity else None
    del chunk_intensity

    pcd_f, int_f = _downsample_pcd(pcd_m, m_int, voxel_size)
    del pcd_m, m_int

    pts = np.asarray(pcd_f.points)
    cols = np.asarray(pcd_f.colors) if has_color and len(pcd_f.colors) > 0 else None
    return pts, cols, int_f, n_total


# ── Salvataggio ───────────────────────────────────────────────────────

def _save_to_las(output_path, all_points, all_colors, all_intensity):
    points = np.vstack(all_points)
    fmt = 2 if all_colors and all_colors[0] is not None else 0
    las = laspy.create(point_format=fmt, file_version="1.4")
    las.header.offsets = np.min(points, axis=0)
    las.header.scales = [0.0001, 0.0001, 0.0001]

    las.x = points[:, 0]
    las.y = points[:, 1]
    las.z = points[:, 2]

    if all_colors and all_colors[0] is not None:
        colors = np.vstack(all_colors)
        las.red = (colors[:, 0] * 65535).astype(np.uint16)
        las.green = (colors[:, 1] * 65535).astype(np.uint16)
        las.blue = (colors[:, 2] * 65535).astype(np.uint16)

    if all_intensity and all_intensity[0] is not None:
        intensity = np.concatenate(all_intensity)
        if intensity.max() > 0:
            intensity = (intensity / intensity.max() * 65535).astype(np.uint16)
        las.intensity = intensity

    las.write(output_path)


def _save_to_e57(output_path, all_points, all_colors, all_intensity):
    points = np.vstack(all_points)
    raw = {
        "cartesianX": points[:, 0],
        "cartesianY": points[:, 1],
        "cartesianZ": points[:, 2],
    }
    if all_colors and all_colors[0] is not None:
        colors = np.vstack(all_colors)
        raw["colorRed"] = (colors[:, 0] * 255).astype(np.uint8)
        raw["colorGreen"] = (colors[:, 1] * 255).astype(np.uint8)
        raw["colorBlue"] = (colors[:, 2] * 255).astype(np.uint8)

    if all_intensity and all_intensity[0] is not None:
        raw["intensity"] = np.concatenate(all_intensity)

    e57_out = pye57.E57(output_path, mode="w")
    e57_out.write_scan_raw(raw)
    del e57_out
