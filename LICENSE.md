# Licence

This repository has three parts under three licences.

## 1. Station records: Dubai Open Data Licence

The station ids, names and positions in `gtfs/stops.txt` and the order of stations in `reference/patterns.csv` are
derived from open data of the Roads and Transport Authority (RTA), published on the Dubai Data portal
(https://data.dubai/) under the portal's **Open Data Licence**, by way of https://github.com/taza-ae/dubai-metro.
They remain under that licence:

- Credit the Roads and Transport Authority as the source.
- Do not suggest that RTA endorses your work.

RTA has not reviewed or endorsed this feed. Its name is used only to state the source and to name the operator of the
trains, as GTFS asks in `agency.txt`.

## 2. Taza's work: CC BY 4.0

The reference schedule (`gtfs/trips.txt`, `gtfs/stop_times.txt`, `gtfs/calendar.txt`, the assumed minutes in
`reference/patterns.csv`, `reference/service.csv`), the arrangement of the Arabic names in `gtfs/translations.txt`,
`README.md`, `llms.txt` and the page `index.html` are made by Taza (https://taza.ae/) and released under the
**Creative Commons Attribution 4.0 International licence (CC BY 4.0)**: https://creativecommons.org/licenses/by/4.0/

You may copy, share and adapt them for any purpose, including commercial use, if you give credit. In an app, a website
or an AI product, this line with its link is enough:

> Source: Taza (https://taza.ae), dubai-metro-gtfs

Say if you changed them. The whole archive `dubai-metro-gtfs.zip` holds parts 1 and 2 together.

## 3. The code: MIT

The scripts in `scripts/` are released under the MIT licence:

> Copyright (c) 2026 Taza (https://taza.ae)
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
> rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
> persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
> Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
> WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
> COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
> OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## What these licences do not cover

The website taza.ae, its pages, its data files, its design, the name Taza and its pictures, including `img/cover.png`,
`img/taza-wordmark.png` and the social preview picture, are not covered by these licences; the site's own terms apply
there: https://taza.ae/terms/

## No warranty

Everything here is given as it is, without warranty. The times in this feed are a reference schedule built on
assumptions and are not the operator's timetable; do not plan a journey by them.
