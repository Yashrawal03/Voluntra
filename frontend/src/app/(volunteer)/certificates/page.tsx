"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Award, Download, ShieldCheck, Search, Eye } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { formatDate } from "@/lib/formatters";
import { CertificateItem } from "@/types/certificate.types";

export default function CertificatesPage() {
  const [search, setSearch] = useState("");
  const [selectedCert, setSelectedCert] = useState<CertificateItem | null>(null);

  const { data: certificates = [], isLoading } = useQuery({
    queryKey: ["volunteer-my-certificates"],
    queryFn: () => volunteerService.getMyCertificates(),
  });

  const filteredCerts = certificates.filter(
    (c) =>
      !search ||
      c.certificate_number.toLowerCase().includes(search.toLowerCase()) ||
      (c.event_title || "").toLowerCase().includes(search.toLowerCase())
  );

  const handleDownload = (cert: CertificateItem) => {
    toast.success(`Downloading PDF certificate #${cert.certificate_number}...`);
    // Simulated PDF Download
    const blob = new Blob([`Voluntra Certificate #${cert.certificate_number}`], { type: "application/pdf" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Certificate_${cert.certificate_number}.pdf`;
    a.click();
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Verified Certificates"
        description="View and download your official PDF certificates earned from completed volunteer drives."
      />

      {/* Search Bar */}
      <div className="relative w-full max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <Input
          placeholder="Search by certificate ID or event title..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9"
        />
      </div>

      {/* Certificate Gallery Grid */}
      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : filteredCerts.length === 0 ? (
        <EmptyState
          title="No Certificates Yet"
          description="Complete volunteer event drives to automatically earn official verified certificates."
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredCerts.map((cert) => (
            <Card
              key={cert.id}
              className="group border-indigo-100 bg-gradient-to-b from-white to-indigo-50/30 dark:border-indigo-900/40 dark:from-slate-900 dark:to-slate-900/80 hover:shadow-xl transition-all duration-300"
            >
              <CardContent className="p-6 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white font-bold shadow-md shadow-indigo-600/20">
                    <Award className="h-5 w-5" />
                  </div>
                  <span className="text-[10px] font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full dark:bg-emerald-950/60 dark:text-emerald-400">
                    <ShieldCheck className="inline h-3 w-3 mr-0.5" /> VERIFIED
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 transition-colors line-clamp-1">
                    {cert.event_title || "Community Impact Award"}
                  </h3>
                  <p className="text-xs font-mono text-slate-500 mt-1">ID: #{cert.certificate_number}</p>
                </div>

                <div className="text-xs text-slate-400 border-t border-slate-100 dark:border-slate-800 pt-3">
                  Issued on: <span className="font-semibold text-slate-700 dark:text-slate-300">{formatDate(cert.issued_at)}</span>
                </div>

                <div className="flex items-center gap-2 pt-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedCert(cert)}
                    className="flex-1 text-xs font-semibold"
                  >
                    <Eye className="mr-1.5 h-3.5 w-3.5" /> Preview
                  </Button>
                  <Button
                    size="sm"
                    onClick={() => handleDownload(cert)}
                    className="flex-1 text-xs font-semibold"
                  >
                    <Download className="mr-1.5 h-3.5 w-3.5" /> Download
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Preview Modal */}
      {selectedCert && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 p-4 backdrop-blur-sm">
          <div className="w-full max-w-2xl rounded-3xl border border-amber-200/80 bg-slate-900 p-8 text-white shadow-2xl space-y-6 relative overflow-hidden">
            <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-amber-500/10 blur-3xl" />

            <div className="text-center space-y-2 border-b border-slate-800 pb-6">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-500/20 text-amber-400 border border-amber-500/30">
                <Award className="h-8 w-8" />
              </div>
              <h2 className="text-2xl font-black uppercase tracking-wider text-amber-300">
                Certificate of Appreciation
              </h2>
              <p className="text-xs text-slate-400">Voluntra Social Impact Recognition</p>
            </div>

            <div className="text-center space-y-3 py-4">
              <p className="text-xs text-slate-400">This is to certify that</p>
              <h3 className="text-2xl font-bold text-white underline decoration-amber-400 underline-offset-8">
                {selectedCert.volunteer_name || "Voluntra Member"}
              </h3>
              <p className="text-xs text-slate-300 max-w-md mx-auto leading-relaxed pt-2">
                has successfully completed volunteer service for{" "}
                <span className="font-bold text-white">{selectedCert.event_title}</span>.
              </p>
            </div>

            <div className="flex items-center justify-between text-xs text-slate-400 border-t border-slate-800 pt-4">
              <span>Certificate ID: #{selectedCert.certificate_number}</span>
              <span>Issued: {formatDate(selectedCert.issued_at)}</span>
            </div>

            <div className="flex items-center justify-end gap-3 pt-2">
              <Button variant="outline" size="sm" onClick={() => setSelectedCert(null)} className="text-white border-slate-700 hover:bg-slate-800">
                Close
              </Button>
              <Button size="sm" onClick={() => handleDownload(selectedCert)}>
                <Download className="mr-1.5 h-3.5 w-3.5" /> Download PDF
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
