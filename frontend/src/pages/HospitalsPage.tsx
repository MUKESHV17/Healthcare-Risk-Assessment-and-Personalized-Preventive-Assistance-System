import { useEffect, useState } from "react";
import {
  Crosshair,
  ExternalLink,
  Hospital as HospitalIcon,
  MapPin,
  Phone,
  Search,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { useSearchParams } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { HospitalMap } from "@/components/common/HospitalMap";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useToast } from "@/contexts/ToastContext";
import {
  extractApiError,
  listAssessmentsApi,
  searchHospitalsApi,
  type HospitalItem,
  type HospitalSearchResponse,
} from "@/lib/api";

const SPECIALTIES = [
  { value: "", label: "All Hospitals & Clinics" },
  { value: "Diabetologist / Endocrinologist", label: "Diabetologist / Endocrinologist" },
  { value: "Cardiologist", label: "Cardiologist" },
  { value: "Nephrologist", label: "Nephrologist" },
  { value: "Hepatologist / Gastroenterologist", label: "Hepatologist / Gastroenterologist" },
  { value: "General Physician", label: "General Physician" },
];

export function HospitalsPage() {
  const { t } = useTranslation();
  const { toast } = useToast();
  const [searchParams] = useSearchParams();

  const [city, setCity] = useState("Chennai");
  const [specialty, setSpecialty] = useState(searchParams.get("specialty") ?? "");
  const [radius, setRadius] = useState(5000);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<HospitalSearchResponse | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  // Prefill specialty from latest assessment if query param wasn't provided
  useEffect(() => {
    if (searchParams.get("specialty")) return;
    listAssessmentsApi()
      .then((rows) => {
        const topSpec = rows[0]?.plan?.specialist_recommendations?.[0]?.specialist_en;
        if (topSpec && !topSpec.includes("General Physician")) {
          setSpecialty(topSpec);
        }
      })
      .catch(() => {
        /* optional prefill */
      });
  }, [searchParams]);

  const runSearch = async (opts: { lat?: number; lng?: number; city?: string }) => {
    setLoading(true);
    try {
      const res = await searchHospitalsApi({
        ...opts,
        radius,
        specialty,
      });
      setResponse(res);
      setSelectedId(res.hospitals[0]?.id ?? null);
    } catch (err) {
      toast({
        variant: "error",
        title: "Hospital lookup failed",
        description: extractApiError(err),
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void runSearch({ city: "Chennai" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      toast({
        variant: "error",
        title: "Geolocation unavailable",
        description: "Please type your city or area instead.",
      });
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        void runSearch({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
        });
      },
      () => {
        toast({
          variant: "error",
          title: "Location permission denied",
          description: "Enter your city or pincode to search nearby care.",
        });
      }
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
          {t("hospitals.title")}
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          {t("hospitals.subtitle")}
        </p>
      </div>

      {/* Search Controls */}
      <Card>
        <CardContent className="grid gap-3 pt-5 sm:grid-cols-12">
          <div className="sm:col-span-4">
            <label className="mb-1 block text-xs font-semibold text-muted-foreground">
              {t("hospitals.cityLabel")}
            </label>
            <div className="relative">
              <MapPin className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <input
                type="text"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="Chennai, Coimbatore, Madurai..."
                className="h-10 w-full rounded-xl border border-input bg-background pl-9 pr-3 text-sm"
              />
            </div>
          </div>

          <div className="sm:col-span-4">
            <label className="mb-1 block text-xs font-semibold text-muted-foreground">
              {t("hospitals.specialtyLabel")}
            </label>
            <select
              aria-label={t("hospitals.specialtyLabel")}
              value={specialty}
              onChange={(e) => setSpecialty(e.target.value)}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            >
              {SPECIALTIES.map((s) => (
                <option key={s.value} value={s.value}>
                  {s.label}
                </option>
              ))}
            </select>
          </div>

          <div className="sm:col-span-2">
            <label className="mb-1 block text-xs font-semibold text-muted-foreground">
              {t("hospitals.radiusLabel")}
            </label>
            <select
              aria-label={t("hospitals.radiusLabel")}
              value={radius}
              onChange={(e) => setRadius(Number(e.target.value))}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            >
              <option value={3000}>3 km</option>
              <option value={5000}>5 km</option>
              <option value={10000}>10 km</option>
              <option value={20000}>20 km</option>
            </select>
          </div>

          <div className="flex items-end gap-2 sm:col-span-2">
            <Button
              variant="gradient"
              className="w-full"
              loading={loading}
              onClick={() => runSearch({ city })}
            >
              <Search className="h-4 w-4" />
              <span>{t("hospitals.searchBtn")}</span>
            </Button>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 border-t border-border pt-3 sm:col-span-12">
            <Button variant="outline" size="sm" onClick={handleUseMyLocation}>
              <Crosshair className="h-3.5 w-3.5" />
              <span>{t("hospitals.useLocation")}</span>
            </Button>
            <p className="text-xs text-muted-foreground">
              {t("hospitals.osmNote")}
            </p>
          </div>
        </CardContent>
      </Card>

      {response?.notice && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-950 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-100">
          {response.notice}
        </div>
      )}

      {loading ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Skeleton className="h-80 w-full lg:col-span-6" />
          <div className="space-y-3 lg:col-span-6">
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-24 w-full" />
          </div>
        </div>
      ) : response && response.center ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="lg:col-span-6">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base">
                  Map — {response.resolved_location}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <HospitalMap
                  center={response.center}
                  hospitals={response.hospitals}
                  selectedId={selectedId}
                  onSelect={(h: HospitalItem) => setSelectedId(h.id)}
                />
              </CardContent>
            </Card>
          </div>

          <div className="space-y-3 lg:col-span-6">
            {response.hospitals.length === 0 ? (
              <EmptyState
                icon={<HospitalIcon className="h-7 w-7" />}
                title={t("hospitals.emptyTitle")}
                description={t("hospitals.emptyDesc")}
              />
            ) : (
              response.hospitals.map((h) => (
                <Card
                  key={h.id}
                  onClick={() => setSelectedId(h.id)}
                  className={
                    selectedId === h.id
                      ? "cursor-pointer border-primary ring-2 ring-primary/20"
                      : "cursor-pointer hover:border-primary/40"
                  }
                >
                  <CardContent className="space-y-2 pt-4">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <h3 className="text-sm font-bold">{h.name}</h3>
                        <p className="text-xs text-muted-foreground">{h.address}</p>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {h.specialty_match && (
                          <Badge variant="low">Specialty Match</Badge>
                        )}
                        <Badge variant="secondary">{h.distance_km} km</Badge>
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs">
                      <span className="inline-flex items-center gap-1 text-muted-foreground">
                        <Phone className="h-3.5 w-3.5" />
                        {h.phone ?? "Phone not listed"}
                      </span>
                      <a
                        href={h.google_maps_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-semibold text-primary hover:underline"
                      >
                        <span>{t("hospitals.directions")}</span>
                        <ExternalLink className="h-3.5 w-3.5" />
                      </a>
                    </div>
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </div>
      ) : null}

      <DisclaimerBanner />
    </div>
  );
}
