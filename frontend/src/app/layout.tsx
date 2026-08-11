import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "POS GIS Dashboard | Geographic Visualization",
  description:
    "High-performance GIS dashboard for visualizing and filtering over 350,000 Point of Sale records with real-time map rendering and hierarchical data filtering.",
  keywords: ["GIS", "POS", "Map", "Dashboard", "PostGIS", "MapLibre"],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
