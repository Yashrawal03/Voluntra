import { LandingNavbar } from "@/components/landing/navbar";
import { HeroSection } from "@/components/landing/hero-section";
import { TrustedBySection } from "@/components/landing/trusted-by-section";
import { FeaturesSection } from "@/components/landing/features-section";
import { HowItWorksSection } from "@/components/landing/how-it-works-section";
import { StatsSection } from "@/components/landing/stats-section";
import { WhyChooseSection } from "@/components/landing/why-choose-section";
import { TestimonialsSection } from "@/components/landing/testimonials-section";
import { FAQSection } from "@/components/landing/faq-section";
import { CTASection } from "@/components/landing/cta-section";
import { LandingFooter } from "@/components/landing/footer";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50 dark:bg-slate-950 font-sans selection:bg-indigo-500 selection:text-white">
      {/* Section 1: Sticky Navbar */}
      <LandingNavbar />

      <main className="flex-1">
        {/* Section 2: Hero Section */}
        <HeroSection />

        {/* Section 3: Trusted By Logos */}
        <TrustedBySection />

        {/* Section 4: Features Grid */}
        <FeaturesSection />

        {/* Section 5: How It Works Workflow */}
        <HowItWorksSection />

        {/* Section 6: Statistics Counters */}
        <StatsSection />

        {/* Section 7: Why Choose Voluntra */}
        <WhyChooseSection />

        {/* Section 8: Testimonials */}
        <TestimonialsSection />

        {/* Section 9: FAQ Accordion */}
        <FAQSection />

        {/* Section 10: Call To Action Banner */}
        <CTASection />
      </main>

      {/* Section 11: Landing Footer */}
      <LandingFooter />
    </div>
  );
}
