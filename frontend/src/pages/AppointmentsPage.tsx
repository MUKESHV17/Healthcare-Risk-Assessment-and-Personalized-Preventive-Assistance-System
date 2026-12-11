import { useEffect, useMemo, useState } from "react";
import {
  CalendarClock,
  CheckCircle2,
  Clock,
  Info,
  MapPin,
  Stethoscope,
  XCircle,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { useSearchParams } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { Skeleton } from "@/components/ui/skeleton";
import { useToast } from "@/contexts/ToastContext";
import {
  createAppointmentApi,
  extractApiError,
  listAppointmentsApi,
  listAssessmentsApi,
  listSampleDoctorsApi,
  updateAppointmentApi,
  type DemoAppointment,
  type SampleDoctor,
} from "@/lib/api";
import { cn } from "@/lib/utils";

const SPECIALTY_OPTIONS = [
  "All",
  "Diabetologist / Endocrinologist",
  "Cardiologist",
  "Nephrologist",
  "Hepatologist / Gastroenterologist",
  "General Physician",
];

export function AppointmentsPage() {
  const { t } = useTranslation();
  const { toast } = useToast();
  const [searchParams] = useSearchParams();

  const [specialty, setSpecialty] = useState(
    searchParams.get("specialty") ?? "All"
  );
  const [doctors, setDoctors] = useState<SampleDoctor[]>([]);
  const [appointments, setAppointments] = useState<DemoAppointment[]>([]);
  const [loading, setLoading] = useState(true);

  const [selectedDoctor, setSelectedDoctor] = useState<SampleDoctor | null>(null);
  const [selectedDate, setSelectedDate] = useState(() => {
    const d = new Date(Date.now() + 3 * 86400 * 1000);
    return d.toISOString().slice(0, 10);
  });
  const [selectedSlot, setSelectedSlot] = useState<string>("");
  const [confirmedAppt, setConfirmedAppt] = useState<DemoAppointment | null>(null);
  const [booking, setBooking] = useState(false);

  // Reschedule modal
  const [rescheduleTarget, setRescheduleTarget] = useState<DemoAppointment | null>(null);
  const [newDate, setNewDate] = useState("");
  const [newTime, setNewTime] = useState("10:30");

  useEffect(() => {
    if (searchParams.get("specialty")) return;
    listAssessmentsApi()
      .then((rows) => {
        const topSpec = rows[0]?.plan?.specialist_recommendations?.[0]?.specialist_en;
        if (topSpec && SPECIALTY_OPTIONS.includes(topSpec)) {
          setSpecialty(topSpec);
        }
      })
      .catch(() => {
        /* optional */
      });
  }, [searchParams]);

  const loadData = async (specFilter: string) => {
    setLoading(true);
    try {
      const [docRes, apptRes] = await Promise.all([
        listSampleDoctorsApi(specFilter === "All" ? undefined : specFilter),
        listAppointmentsApi(),
      ]);
      setDoctors(docRes.doctors);
      setAppointments(apptRes);
      if (docRes.doctors.length > 0) {
        setSelectedDoctor((prev) =>
          prev && docRes.doctors.some((d) => d.id === prev.id)
            ? prev
            : docRes.doctors[0]
        );
      } else {
        setSelectedDoctor(null);
      }
    } catch (err) {
      toast({
        variant: "error",
        title: "Could not load appointments",
        description: extractApiError(err),
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData(specialty);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [specialty]);

  useEffect(() => {
    if (selectedDoctor) {
      setSelectedSlot(selectedDoctor.slots[0] ?? "10:00");
    }
  }, [selectedDoctor]);

  const handleBookDemo = async () => {
    if (!selectedDoctor || !selectedDate || !selectedSlot) return;
    setBooking(true);
    try {
      const isoDt = new Date(`${selectedDate}T${selectedSlot}:00`).toISOString();
      const created = await createAppointmentApi({
        doctor_name: selectedDoctor.name,
        specialty: selectedDoctor.specialty,
        hospital: selectedDoctor.hospital,
        datetime: isoDt,
      });
      setConfirmedAppt(created);
      setAppointments((prev) => [created, ...prev]);
      toast({
        variant: "success",
        title: "Demo appointment scheduled",
        description: t("common.demoBadge"),
      });
    } catch (err) {
      toast({
        variant: "error",
        title: "Booking failed",
        description: extractApiError(err),
      });
    } finally {
      setBooking(false);
    }
  };

  const handleCancel = async (id: number) => {
    try {
      const updated = await updateAppointmentApi(id, { status: "cancelled" });
      setAppointments((prev) => prev.map((a) => (a.id === id ? updated : a)));
      toast({ variant: "info", title: "Demo appointment cancelled" });
    } catch (err) {
      toast({ variant: "error", title: "Cancel failed", description: extractApiError(err) });
    }
  };

  const handleRescheduleSave = async () => {
    if (!rescheduleTarget || !newDate || !newTime) return;
    try {
      const isoDt = new Date(`${newDate}T${newTime}:00`).toISOString();
      const updated = await updateAppointmentApi(rescheduleTarget.id, {
        datetime: isoDt,
        status: "scheduled",
      });
      setAppointments((prev) =>
        prev.map((a) => (a.id === rescheduleTarget.id ? updated : a))
      );
      setRescheduleTarget(null);
      toast({ variant: "success", title: "Demo appointment rescheduled" });
    } catch (err) {
      toast({
        variant: "error",
        title: "Reschedule failed",
        description: extractApiError(err),
      });
    }
  };

  const upcomingCount = useMemo(
    () =>
      appointments.filter(
        (a) =>
          a.status === "scheduled" &&
          new Date(a.datetime).getTime() >= Date.now() - 3600 * 1000
      ).length,
    [appointments]
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Badge variant="moderate" className="mb-2">
            <Info className="h-3.5 w-3.5" />
            <span>{t("appointments.demoBanner")}</span>
          </Badge>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("appointments.title")}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {t("appointments.subtitle")}
          </p>
        </div>

        <Badge variant="outline">{upcomingCount} Scheduled (Demo)</Badge>
      </div>

      {confirmedAppt && (
        <Card className="border-emerald-300 bg-emerald-50/70 dark:border-emerald-800 dark:bg-emerald-950/40">
          <CardContent className="flex flex-wrap items-center justify-between gap-4 pt-5">
            <div className="flex items-start gap-3">
              <CheckCircle2 className="mt-0.5 h-5 w-5 text-emerald-600" />
              <div>
                <p className="text-sm font-bold">
                  {t("appointments.confirmedTitle")} — {confirmedAppt.doctor_name}
                </p>
                <p className="text-xs text-muted-foreground">
                  {confirmedAppt.hospital} ·{" "}
                  {new Date(confirmedAppt.datetime).toLocaleString()}
                </p>
              </div>
            </div>
            <Badge variant="moderate">{t("common.demoBadge")}</Badge>
          </CardContent>
        </Card>
      )}

      {/* Booking Flow */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-4 lg:col-span-7">
          <Card>
            <CardHeader className="pb-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <CardTitle className="text-base">
                  1. {t("appointments.pickDoctor")}
                </CardTitle>
                <select
                  aria-label="Filter specialty"
                  value={specialty}
                  onChange={(e) => setSpecialty(e.target.value)}
                  className="h-9 rounded-xl border border-input bg-background px-3 text-xs font-semibold"
                >
                  {SPECIALTY_OPTIONS.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {loading ? (
                <Skeleton className="h-44 w-full" />
              ) : (
                doctors.map((doc) => {
                  const active = selectedDoctor?.id === doc.id;
                  return (
                    <div
                      key={doc.id}
                      onClick={() => setSelectedDoctor(doc)}
                      role="button"
                      tabIndex={0}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          setSelectedDoctor(doc);
                        }
                      }}
                      className={cn(
                        "cursor-pointer rounded-2xl border p-4 transition-colors",
                        active
                          ? "border-primary bg-accent/40 ring-2 ring-primary/15"
                          : "border-border hover:border-primary/40"
                      )}
                    >
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <p className="text-sm font-bold">{doc.name}</p>
                          <p className="text-xs font-medium text-primary">
                            {doc.specialty}
                          </p>
                          <p className="mt-1 flex items-center gap-1 text-xs text-muted-foreground">
                            <MapPin className="h-3.5 w-3.5" />
                            {doc.hospital} ({doc.city})
                          </p>
                        </div>
                        <div className="text-right text-xs">
                          <Badge variant="outline">₹{doc.fee_inr} (Demo)</Badge>
                          <p className="mt-1 text-muted-foreground">
                            {doc.experience_years} yrs exp
                          </p>
                        </div>
                      </div>
                      <p className="mt-2 text-[11px] text-muted-foreground">
                        Languages: {doc.languages.join(", ")}
                      </p>
                    </div>
                  );
                })
              )}
            </CardContent>
          </Card>
        </div>

        {/* Step 2: Slot & Confirm */}
        <div className="space-y-4 lg:col-span-5">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                2. {t("appointments.pickSlot")}
              </CardTitle>
              <CardDescription>{t("appointments.demoBanner")}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {selectedDoctor ? (
                <>
                  <div className="rounded-xl bg-muted/50 p-3 text-xs">
                    <p className="font-bold">{selectedDoctor.name}</p>
                    <p className="text-muted-foreground">{selectedDoctor.hospital}</p>
                  </div>

                  <div>
                    <label className="mb-1.5 block text-xs font-semibold">
                      {t("appointments.selectDate")}
                    </label>
                    <input
                      type="date"
                      value={selectedDate}
                      onChange={(e) => setSelectedDate(e.target.value)}
                      className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                    />
                  </div>

                  <div>
                    <span className="mb-1.5 block text-xs font-semibold">
                      {t("appointments.selectTime")}
                    </span>
                    <div className="flex flex-wrap gap-2">
                      {selectedDoctor.slots.map((slot) => (
                        <button
                          key={slot}
                          type="button"
                          onClick={() => setSelectedSlot(slot)}
                          className={cn(
                            "rounded-xl border px-3 py-2 text-xs font-semibold transition-colors",
                            selectedSlot === slot
                              ? "border-primary bg-primary text-primary-foreground"
                              : "border-border bg-card hover:bg-muted"
                          )}
                        >
                          {slot}
                        </button>
                      ))}
                    </div>
                  </div>

                  <Button
                    variant="gradient"
                    className="w-full"
                    loading={booking}
                    onClick={handleBookDemo}
                  >
                    <CalendarClock className="h-4 w-4" />
                    <span>{t("appointments.confirmBtn")}</span>
                  </Button>
                </>
              ) : (
                <p className="text-sm text-muted-foreground">
                  Select a sample doctor on the left to choose a demo slot.
                </p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Appointments List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Stethoscope className="h-4 w-4 text-primary" />
            <span>{t("appointments.myAppointments")}</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {appointments.length === 0 ? (
            <EmptyState
              title="No demo appointments booked yet"
              description="Choose a sample doctor and time slot above to try the demo booking workflow."
            />
          ) : (
            appointments.map((appt) => {
              const isPast = new Date(appt.datetime).getTime() < Date.now();
              return (
                <div
                  key={appt.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-border p-4"
                >
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold">{appt.doctor_name}</span>
                      <Badge variant="moderate">DEMO</Badge>
                      <Badge
                        variant={
                          appt.status === "cancelled"
                            ? "high"
                            : isPast
                            ? "outline"
                            : "low"
                        }
                      >
                        {appt.status === "cancelled"
                          ? "Cancelled"
                          : isPast
                          ? "Past"
                          : "Upcoming"}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {appt.specialty} · {appt.hospital}
                    </p>
                    <p className="flex items-center gap-1 text-xs font-medium">
                      <Clock className="h-3.5 w-3.5 text-primary" />
                      {new Date(appt.datetime).toLocaleString()}
                    </p>
                  </div>

                  {appt.status !== "cancelled" && (
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setRescheduleTarget(appt);
                          setNewDate(new Date(appt.datetime).toISOString().slice(0, 10));
                        }}
                      >
                        {t("appointments.reschedule")}
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleCancel(appt.id)}
                        className="text-destructive"
                      >
                        <XCircle className="h-3.5 w-3.5" />
                        <span>{t("appointments.cancel")}</span>
                      </Button>
                    </div>
                  )}
                </div>
              );
            })
          )}
        </CardContent>
      </Card>

      <DisclaimerBanner />

      <Modal
        open={Boolean(rescheduleTarget)}
        onClose={() => setRescheduleTarget(null)}
        title="Reschedule Demo Appointment"
        description={t("common.demoBadge")}
      >
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">Date</label>
              <input
                type="date"
                value={newDate}
                onChange={(e) => setNewDate(e.target.value)}
                className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Time</label>
              <input
                type="time"
                value={newTime}
                onChange={(e) => setNewTime(e.target.value)}
                className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
              />
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setRescheduleTarget(null)}>
              Cancel
            </Button>
            <Button variant="gradient" onClick={handleRescheduleSave}>
              Save New Slot
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
