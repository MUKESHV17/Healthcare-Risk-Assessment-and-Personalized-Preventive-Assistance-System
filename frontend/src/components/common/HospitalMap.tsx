import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

import type { HospitalItem } from "@/lib/api";

interface HospitalMapProps {
  center: { lat: number; lng: number };
  hospitals: HospitalItem[];
  selectedId?: string | null;
  onSelect?: (hospital: HospitalItem) => void;
}

export function HospitalMap({
  center,
  hospitals,
  selectedId,
  onSelect,
}: HospitalMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current).setView([center.lat, center.lng], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 19,
    }).addTo(map);

    layerRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!map || !layer) return;

    map.setView([center.lat, center.lng], 13);
    layer.clearLayers();

    // User / search center marker
    L.circleMarker([center.lat, center.lng], {
      radius: 8,
      color: "#0284c7",
      fillColor: "#0284c7",
      fillOpacity: 0.9,
      weight: 2,
    })
      .bindPopup("Search location")
      .addTo(layer);

    hospitals.forEach((h) => {
      const isSelected = h.id === selectedId;
      const marker = L.circleMarker([h.lat, h.lng], {
        radius: isSelected ? 10 : 7,
        color: h.specialty_match ? "#0f766e" : "#dc2626",
        fillColor: h.specialty_match ? "#14b8a6" : "#ef4444",
        fillOpacity: 0.85,
        weight: isSelected ? 3 : 2,
      });

      marker.bindPopup(
        `<strong>${h.name}</strong><br/>${h.distance_km} km away<br/><small>${h.address}</small>`
      );
      marker.on("click", () => onSelect?.(h));
      marker.addTo(layer);
    });
  }, [center, hospitals, selectedId, onSelect]);

  return (
    <div
      ref={containerRef}
      aria-label="Map of nearby hospitals"
      className="h-80 w-full overflow-hidden rounded-2xl border border-border sm:h-96"
    />
  );
}
