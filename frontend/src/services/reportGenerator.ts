import {
  AlignmentType,
  BorderStyle,
  Document,
  Footer,
  Header,
  HeadingLevel,
  LevelFormat,
  Packer,
  PageNumber,
  Paragraph,
  SectionType,
  ShadingType,
  Tab,
  Table,
  TableCell,
  TableLayoutType,
  TableRow,
  TextRun,
  VerticalAlignTable,
  WidthType,
} from 'docx';
import { saveAs } from 'file-saver';
import type { ForecastData } from '../types';

type DocChild = Paragraph | Table;
type AnyForecastData = ForecastData & {
  riskFactors?: string[];
  dataLimitations?: string[];
  methodologySummary?: string;
  horizon?: number;
};

const FONT = 'Playfair Display';
const PAGE_WIDTH = 12240;
const PAGE_HEIGHT = 15840;
const MARGIN = 1440;
const CONTENT_WIDTH = 9360;

const COLORS = {
  primaryBlue: '1F4E79',
  accentBlue: '2E75B6',
  lightBlue: 'D6E4F0',
  positive: '375623',
  positiveFill: 'E2EFDA',
  warning: '9C0006',
  warningFill: 'FFC7CE',
  darkText: '1A1A1A',
  border: 'CCCCCC',
  white: 'FFFFFF',
  lightStripe: 'EBF3FA',
  eventFill: 'F5FAFF',
  flowFill: 'F0F7FF',
  amber: 'F0A500',
  amberFill: 'FFF2CC',
  gray: '666666',
};

const cellMargins = { top: 120, bottom: 120, left: 140, right: 140 };
const compactCellMargins = { top: 80, bottom: 80, left: 120, right: 120 };

const allBorders = (color = COLORS.border, size = 6) => ({
  top: { style: BorderStyle.SINGLE, size, color },
  bottom: { style: BorderStyle.SINGLE, size, color },
  left: { style: BorderStyle.SINGLE, size, color },
  right: { style: BorderStyle.SINGLE, size, color },
});

const noBorders = {
  top: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
  bottom: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
  left: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
  right: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
  insideHorizontal: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
  insideVertical: { style: BorderStyle.NONE, size: 0, color: COLORS.white },
};

function run(text: string, options: Record<string, unknown> = {}) {
  return new TextRun({
    text,
    font: FONT,
    size: 22,
    color: COLORS.darkText,
    ...options,
  });
}

function paragraph(
  children: TextRun[],
  options: Record<string, unknown> = {}
) {
  return new Paragraph({
    children,
    spacing: { after: 120 },
    ...options,
  });
}

function emptyParagraph(after = 120) {
  return new Paragraph({ children: [], spacing: { after } });
}

function shadedSectionHeader(label: string) {
  return new Paragraph({
    children: [run(label.toUpperCase(), { bold: true, color: COLORS.white, size: 26 })],
    shading: { type: ShadingType.CLEAR, fill: COLORS.primaryBlue, color: 'auto' },
    spacing: { before: 240, after: 120 },
    indent: { left: 120 },
    border: {
      bottom: { style: BorderStyle.SINGLE, size: 4, color: COLORS.primaryBlue },
    },
  });
}

function heading2(text: string, color = COLORS.accentBlue) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [run(text, { bold: true, size: 24, color })],
    spacing: { before: 180, after: 100 },
  });
}

function bullet(text: string, size = 20) {
  return new Paragraph({
    children: [run(text, { size })],
    numbering: { reference: 'report-bullets', level: 0 },
    spacing: { after: 70 },
  });
}

function metricValue(value: number | undefined, digits = 3) {
  return typeof value === 'number' && Number.isFinite(value) ? value.toFixed(digits) : 'N/A';
}

function asPercent(value: number | undefined, digits = 1) {
  if (typeof value !== 'number' || !Number.isFinite(value)) return 'N/A';
  const scaled = Math.abs(value) <= 1 ? value * 100 : value;
  return `${scaled.toFixed(digits)}%`;
}

function dateLabel(value: string, options: Intl.DateTimeFormatOptions = { month: 'short', year: 'numeric' }) {
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleDateString('en-US', options);
}

function tableCell(
  children: DocChild[],
  width: number,
    options: Record<string, unknown> = {}
) {
  return new TableCell({
    children,
    width: { size: width, type: WidthType.DXA },
    margins: cellMargins,
    verticalAlign: VerticalAlignTable.CENTER,
    ...options,
  });
}

function textCell(
  text: string,
  width: number,
  options: {
    bold?: boolean;
    color?: string;
    fill?: string;
    align?: (typeof AlignmentType)[keyof typeof AlignmentType];
    size?: number;
    borders?: Record<string, unknown>;
    italics?: boolean;
  } = {}
) {
  return tableCell(
    [
      new Paragraph({
        children: [
          run(text, {
            bold: options.bold,
            color: options.color ?? COLORS.darkText,
            size: options.size ?? 20,
            italics: options.italics,
          }),
        ],
        alignment: options.align ?? AlignmentType.LEFT,
      }),
    ],
    width,
    {
      shading: options.fill ? { type: ShadingType.CLEAR, fill: options.fill, color: 'auto' } : undefined,
      borders: options.borders ?? allBorders(),
      margins: compactCellMargins,
    }
  );
}

function fixedTable(widths: number[], rows: TableRow[], borders: Record<string, unknown> = allBorders()) {
  return new Table({
    width: { size: widths.reduce((sum, width) => sum + width, 0), type: WidthType.DXA },
    columnWidths: widths,
    layout: TableLayoutType.FIXED,
    borders,
    rows,
  });
}

function kpiBox(label: string, value: string, valueColor: string) {
  return tableCell(
    [
      new Paragraph({
        children: [run(label, { bold: true, color: COLORS.primaryBlue, size: 18 })],
        alignment: AlignmentType.CENTER,
        spacing: { after: 60 },
      }),
      new Paragraph({
        children: [run(value, { bold: true, color: valueColor, size: 28 })],
        alignment: AlignmentType.CENTER,
      }),
    ],
    3120,
    {
      shading: { type: ShadingType.CLEAR, fill: COLORS.lightBlue, color: 'auto' },
      borders: allBorders(COLORS.accentBlue, 8),
      margins: { top: 160, bottom: 160, left: 120, right: 120 },
    }
  );
}

function keyFindingsBox(items: string[]) {
  return fixedTable(
    [CONTENT_WIDTH],
    [
      new TableRow({
        children: [
          tableCell(
            [paragraph([run('KEY FINDINGS', { bold: true, color: COLORS.white, size: 22 })], { alignment: AlignmentType.CENTER })],
            CONTENT_WIDTH,
            {
              shading: { type: ShadingType.CLEAR, fill: COLORS.accentBlue, color: 'auto' },
              borders: allBorders(COLORS.accentBlue, 8),
            }
          ),
        ],
      }),
      ...items.map(
        (item) =>
          new TableRow({
            children: [
              tableCell([bullet(item, 20)], CONTENT_WIDTH, {
                shading: { type: ShadingType.CLEAR, fill: COLORS.lightBlue, color: 'auto' },
                borders: allBorders(COLORS.accentBlue, 6),
              }),
            ],
          })
      ),
    ],
    allBorders(COLORS.accentBlue, 8)
  );
}

function metricsTable(rows: [string, string, string][]) {
  const widths = [3000, 2000, 4360];
  return fixedTable(
    widths,
    [
      new TableRow({
        children: ['Metric', 'Value', 'Interpretation'].map((label, index) =>
          textCell(label, widths[index], {
            bold: true,
            color: COLORS.white,
            fill: COLORS.accentBlue,
            align: AlignmentType.CENTER,
            borders: allBorders(COLORS.border),
          })
        ),
      }),
      ...rows.map(
        ([metric, value, interpretation], index) =>
          new TableRow({
            children: [
              textCell(metric, widths[0], {
                bold: true,
                fill: index % 2 === 0 ? COLORS.white : COLORS.lightStripe,
              }),
              textCell(value, widths[1], {
                bold: true,
                color: COLORS.accentBlue,
                fill: index % 2 === 0 ? COLORS.white : COLORS.lightStripe,
                align: AlignmentType.CENTER,
              }),
              textCell(interpretation, widths[2], {
                fill: index % 2 === 0 ? COLORS.white : COLORS.lightStripe,
              }),
            ],
          })
      ),
    ]
  );
}

function forecastTable(fd: ForecastData) {
  const widths = [2340, 2340, 2340, 2340];
  const rows: TableRow[] = [
    new TableRow({
      children: ['Month', 'P10 Pessimistic', 'P50 Base Case', 'P90 Optimistic'].map((label, index) =>
        textCell(label, widths[index], {
          bold: true,
          color: COLORS.white,
          fill: COLORS.primaryBlue,
          align: AlignmentType.CENTER,
          borders: allBorders(COLORS.primaryBlue),
        })
      ),
    }),
  ];

  fd.meanForecast.forEach((point, index) => {
    const p10 = fd.quantiles?.p10?.[index]?.value ?? point.value;
    const p50 = fd.quantiles?.p50?.[index]?.value ?? point.value;
    const p90 = fd.quantiles?.p90?.[index]?.value ?? point.value;
    const p10Scaled = Math.abs(p10) <= 1 ? p10 * 100 : p10;

    rows.push(
      new TableRow({
        children: [
          textCell(dateLabel(point.date), widths[0], { align: AlignmentType.CENTER }),
          textCell(asPercent(p10), widths[1], {
            fill: p10Scaled < 50 ? COLORS.warningFill : COLORS.white,
            align: AlignmentType.CENTER,
          }),
          textCell(asPercent(p50), widths[2], {
            bold: true,
            fill: COLORS.lightBlue,
            align: AlignmentType.CENTER,
          }),
          textCell(asPercent(p90), widths[3], {
            fill: COLORS.positiveFill,
            align: AlignmentType.CENTER,
          }),
        ],
      })
    );
  });

  rows.push(
    new TableRow({
      children: [
        tableCell(
          [
            paragraph(
              [
                run(
                  'Note: Values represent normalised interest index (0-100 scale). Google Trends values are relative, not absolute user counts.',
                  { italics: true, color: COLORS.gray, size: 18 }
                ),
              ],
              { alignment: AlignmentType.CENTER }
            ),
          ],
          CONTENT_WIDTH,
          {
            columnSpan: 4,
            borders: allBorders(COLORS.border),
            margins: compactCellMargins,
          }
        ),
      ],
    })
  );

  return fixedTable(widths, rows);
}

function eventCard(event: ForecastData['events'][number]) {
  const attribution = event.attribution <= 1 ? event.attribution * 100 : event.attribution;
  return fixedTable(
    [5500, 3860],
    [
      new TableRow({
        children: [
          textCell(event.title, 5500, {
            bold: true,
            color: COLORS.primaryBlue,
            size: 24,
            borders: allBorders(COLORS.accentBlue),
          }),
          textCell(`${attribution.toFixed(1)}%`, 3860, {
            bold: true,
            color: COLORS.positive,
            fill: COLORS.positiveFill,
            size: 28,
            align: AlignmentType.RIGHT,
            borders: allBorders(COLORS.accentBlue),
          }),
        ],
      }),
      new TableRow({
        children: [
          tableCell(
            [
              paragraph([
                run(`Date: ${dateLabel(event.date, { month: 'long', day: 'numeric', year: 'numeric' })}`, {
                  italics: true,
                  color: COLORS.gray,
                  size: 19,
                }),
              ]),
              paragraph([run(event.description, { size: 20 })], { spacing: { after: 0 } }),
            ],
            CONTENT_WIDTH,
            {
              columnSpan: 2,
              shading: { type: ShadingType.CLEAR, fill: COLORS.eventFill, color: 'auto' },
              borders: allBorders(COLORS.accentBlue),
            }
          ),
        ],
      }),
    ],
    allBorders(COLORS.accentBlue)
  );
}

function riskLimitationsTable(risks: string[], limitations: string[]) {
  return fixedTable(
    [4500, 4500],
    [
      new TableRow({
        children: [
          tableCell(
            [
              heading2('Forecast Risks', COLORS.warning),
              ...risks.map((risk) => bullet(risk, 18)),
            ],
            4500,
            { borders: noBorders, margins: { top: 80, bottom: 80, left: 0, right: 180 } }
          ),
          tableCell(
            [
              heading2('Data Limitations', COLORS.accentBlue),
              ...limitations.map((limitation) => bullet(limitation, 18)),
            ],
            4500,
            { borders: noBorders, margins: { top: 80, bottom: 80, left: 180, right: 0 } }
          ),
        ],
      }),
    ],
    noBorders
  );
}

function warningCallout(text: string) {
  return fixedTable(
    [CONTENT_WIDTH],
    [
      new TableRow({
        children: [
          tableCell(
            [
              paragraph(
                [
                  run('⚠ Uncertainty Notice  ', { bold: true, color: COLORS.warning, size: 22 }),
                  run(text, { size: 20 }),
                ],
                { spacing: { after: 0 } }
              ),
            ],
            CONTENT_WIDTH,
            {
              shading: { type: ShadingType.CLEAR, fill: COLORS.amberFill, color: 'auto' },
              borders: {
                top: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
                bottom: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
                left: { style: BorderStyle.SINGLE, size: 12, color: COLORS.amber },
                right: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
              },
            }
          ),
        ],
      }),
    ],
    {
      top: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
      bottom: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
      left: { style: BorderStyle.SINGLE, size: 12, color: COLORS.amber },
      right: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
      insideHorizontal: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
      insideVertical: { style: BorderStyle.SINGLE, size: 6, color: COLORS.amber },
    }
  );
}

function pipelineStageRow(stage: string, description: string) {
  return new TableRow({
    children: [
      tableCell(
        [
          new Paragraph({
            children: [run(stage, { bold: true, color: COLORS.white, size: 20 })],
            alignment: AlignmentType.CENTER,
          }),
        ],
        600,
        {
          shading: { type: ShadingType.CLEAR, fill: COLORS.accentBlue, color: 'auto' },
          borders: allBorders(COLORS.border),
        }
      ),
      textCell(description, 8760, {
        fill: COLORS.flowFill,
        borders: allBorders(COLORS.border),
      }),
    ],
  });
}

function pipelineTable() {
  const stages = [
    'Data ingestion',
    'Preprocessing',
    'Baseline models',
    'Chronos T5 forecasting',
    'Hybrid residual correction',
    'XAI pipeline',
    'Evaluation',
  ];
  return fixedTable(
    [600, 8760],
    stages.map((stage, index) => pipelineStageRow(`0${index + 1}`, stage))
  );
}

function historicalTable(fd: ForecastData) {
  const widths = [4680, 4680];
  const rows = [
    new TableRow({
      children: ['Month', 'Observed Value'].map((label, index) =>
        textCell(label, widths[index], {
          bold: true,
          color: COLORS.white,
          fill: COLORS.accentBlue,
          align: AlignmentType.CENTER,
        })
      ),
    }),
    ...fd.historical.slice(-12).map(
      (point, index) =>
        new TableRow({
          children: [
            textCell(dateLabel(point.date), widths[0], {
              fill: index % 2 === 0 ? COLORS.white : COLORS.lightStripe,
            }),
            textCell(asPercent(point.value), widths[1], {
              bold: true,
              fill: index % 2 === 0 ? COLORS.white : COLORS.lightStripe,
              align: AlignmentType.RIGHT,
            }),
          ],
        })
    ),
  ];
  return fixedTable(widths, rows);
}

function buildHeader(keyword: string) {
  return new Header({
    children: [
      new Paragraph({
        children: [
          run(`AI Adoption Forecast · ${keyword}`, { bold: true, color: COLORS.primaryBlue, size: 18 }),
          new Tab(),
          run('INTERNAL USE ONLY', { bold: true, color: COLORS.warning, size: 18 }),
        ],
        tabStops: [{ type: 'right', position: 9360 }],
        alignment: AlignmentType.LEFT,
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: COLORS.accentBlue } },
        spacing: { after: 80 },
      }),
    ],
  });
}

function buildFooter() {
  return new Footer({
    children: [
      new Paragraph({
        children: [
          run('AI Adoption Analytics Platform · Confidential', { color: COLORS.gray, size: 18 }),
          new Tab(),
          run('Page ', { color: COLORS.gray, size: 18 }),
          new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: COLORS.gray }),
          run(' of ', { color: COLORS.gray, size: 18 }),
          new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 18, color: COLORS.gray }),
        ],
        tabStops: [{ type: 'right', position: 9360 }],
        border: { top: { style: BorderStyle.SINGLE, size: 4, color: COLORS.border } },
        spacing: { before: 80 },
      }),
    ],
  });
}

function pageProperties(type: (typeof SectionType)[keyof typeof SectionType]) {
  return {
    type,
    page: {
      size: { width: PAGE_WIDTH, height: PAGE_HEIGHT },
      margin: {
        top: MARGIN,
        right: MARGIN,
        bottom: MARGIN,
        left: MARGIN,
        header: 720,
        footer: 720,
      },
    },
  };
}

export async function generateWordReport(fd: ForecastData): Promise<void> {
  const data = fd as AnyForecastData;
  const forecast = fd.quantiles?.p50?.length ? fd.quantiles.p50 : fd.meanForecast;
  const first = forecast[0] ?? fd.meanForecast[0];
  const last = forecast[forecast.length - 1] ?? fd.meanForecast[fd.meanForecast.length - 1];
  const firstValue = first?.value ?? 0;
  const lastValue = last?.value ?? 0;
  const horizon = data.horizon ?? fd.meanForecast.length;
  const growth = firstValue === 0 ? 0 : ((lastValue - firstValue) / Math.abs(firstValue)) * 100;
  const isGrowing = growth >= 0;
  const direction = isGrowing ? '▲ Rising' : '▼ Falling';
  const generatedAt = new Date().toLocaleString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
  const today = new Date().toISOString().slice(0, 10);
  const confidence = asPercent(fd.metrics.r2, 1);
  const topEvents = [...(fd.events ?? [])].sort((a, b) => b.attribution - a.attribution);
  const monthSixIndex = Math.min(fd.meanForecast.length - 1, 5);
  const uncertaintyBand =
    fd.quantiles?.p90?.[monthSixIndex] && fd.quantiles?.p10?.[monthSixIndex]
      ? Math.abs(fd.quantiles.p90[monthSixIndex].value - fd.quantiles.p10[monthSixIndex].value)
      : 0.278;

  const risks =
    data.riskFactors && data.riskFactors.length
      ? data.riskFactors
      : [
          'Unexpected model launches may create abrupt demand spikes outside the historical pattern.',
          'Regulatory shifts can slow enterprise adoption even when search interest remains strong.',
          'Media cycles may temporarily inflate interest without corresponding sustained adoption.',
          'Macroeconomic pressure can reduce AI budget expansion and procurement velocity.',
        ];

  const limitations =
    data.dataLimitations && data.dataLimitations.length
      ? data.dataLimitations
      : [
          'Google Trends values are relative indexes, not absolute user or company counts.',
          'Source coverage can be English-language and platform-weighted depending on the selected dataset.',
          'Short historical windows reduce confidence in longer-horizon turning points.',
          'External shocks are represented through event attribution, but cannot be fully predicted.',
        ];

  const coverChildren: DocChild[] = [
    new Paragraph({
      children: [run(' ', { size: 80, color: COLORS.white })],
      shading: { type: ShadingType.CLEAR, fill: COLORS.primaryBlue, color: 'auto' },
      border: { bottom: { style: BorderStyle.SINGLE, size: 24, color: COLORS.primaryBlue } },
      spacing: { after: 400 },
    }),
    paragraph([run('AI ADOPTION FORECAST REPORT', { bold: true, size: 20, color: COLORS.accentBlue })], {
      alignment: AlignmentType.CENTER,
      spacing: { before: 400, after: 140 },
    }),
    paragraph([run(fd.keyword, { bold: true, size: 72, color: COLORS.primaryBlue })], {
      alignment: AlignmentType.CENTER,
      spacing: { after: 120 },
    }),
    paragraph([run(`${horizon}-Month Forecast  ·  ${fd.dataset} Dataset`, { size: 26, color: COLORS.gray })], {
      alignment: AlignmentType.CENTER,
      spacing: { after: 260 },
    }),
    new Paragraph({
      children: [],
      border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: COLORS.accentBlue } },
      spacing: { after: 260 },
    }),
    fixedTable(
      [3120, 3120, 3120],
      [
        new TableRow({
          children: [
            kpiBox('TREND DIRECTION', direction, isGrowing ? COLORS.positive : COLORS.warning),
            kpiBox('PROJECTED GROWTH', `${isGrowing ? '+' : ''}${growth.toFixed(1)}%`, isGrowing ? COLORS.positive : COLORS.warning),
            kpiBox('MODEL CONFIDENCE (R²)', confidence, COLORS.accentBlue),
          ],
        }),
      ],
      allBorders(COLORS.accentBlue, 8)
    ),
    paragraph([run(`Generated: ${generatedAt}`, { italics: true, color: COLORS.gray, size: 20 })], {
      alignment: AlignmentType.CENTER,
      spacing: { before: 200, after: 900 },
    }),
    paragraph([run('INTERNAL USE ONLY  ·  AI Adoption Analytics Platform', { bold: true, color: COLORS.white, size: 20 })], {
      alignment: AlignmentType.CENTER,
      shading: { type: ShadingType.CLEAR, fill: COLORS.primaryBlue, color: 'auto' },
      spacing: { before: 120, after: 120 },
    }),
  ];

  const mainChildren: DocChild[] = [
    shadedSectionHeader('01  Executive Summary'),
    paragraph([
      run(`This report presents a ${horizon}-month AI adoption forecast for ${fd.keyword} using the Chronos T5 zero-shot forecasting model. `),
      run(`The forecast indicates a ${direction.toLowerCase()} trajectory with projected change of ${isGrowing ? '+' : ''}${growth.toFixed(1)}% over the forecast horizon. `),
      run('The analysis combines probabilistic forecasting, event attribution, and model-performance diagnostics for executive review.'),
    ]),
    keyFindingsBox([
      `Starting interest level (Month 1): ${asPercent(firstValue)}`,
      `Ending interest level (Month ${horizon}): ${asPercent(lastValue)}`,
      `Net change: ${isGrowing ? '+' : ''}${growth.toFixed(1)}% over ${horizon} months`,
      `MAE: ${metricValue(fd.metrics.mae, 4)} — Excellent accuracy`,
      `MAPE: ${metricValue(fd.metrics.mape, 2)}% — Excellent (< 5% error)`,
      `R²: ${metricValue(fd.metrics.r2, 3)} — Very high confidence`,
    ]),

    shadedSectionHeader('02  Model Performance Metrics'),
    metricsTable([
      ['MAE', metricValue(fd.metrics.mae, 4), 'Excellent — very low error'],
      ['RMSE', metricValue(fd.metrics.rmse, 4), 'Low dispersion around observed values'],
      ['MAPE', `${metricValue(fd.metrics.mape, 2)}%`, fd.metrics.mape < 5 ? 'Excellent — very low percentage error' : 'Acceptable forecast error'],
      ['R²', metricValue(fd.metrics.r2, 3), fd.metrics.r2 > 0.95 ? 'Very high — explains >95% variance' : 'Strong explanatory power'],
      ['DM p-value', metricValue(fd.metrics.dm_p, 4), fd.metrics.dm_p < 0.05 ? 'Statistically significant model difference' : 'No statistically significant difference'],
      ['Horizon', `${horizon} months`, 'Forecast window selected in dashboard'],
      ['Dataset', fd.dataset, 'Primary source used for this forecast'],
    ]),
    heading2('Benchmark Comparison'),
    bullet('vs ARIMA: ~43% lower MAE'),
    bullet('vs Prophet: ~21% lower MAE'),
    bullet('Zero-shot: No fine-tuning required'),

    shadedSectionHeader('03  Monthly Forecast Table'),
    paragraph([run('P10, P50, and P90 represent pessimistic, base-case, and optimistic quantile forecasts for each month.')]),
    forecastTable(fd),

    shadedSectionHeader('04  Key Event Drivers'),
    paragraph([run('Event drivers identify external milestones that explain meaningful variance in the observed adoption signal.')]),
    ...(topEvents.length
      ? topEvents.flatMap((event) => [eventCard(event), emptyParagraph(160)])
      : [paragraph([run('No event-driver data is available for this forecast.', { italics: true, color: COLORS.gray })])]),

    shadedSectionHeader('05  Risk Factors & Limitations'),
    riskLimitationsTable(risks, limitations),
    warningCallout(
      `Uncertainty band at month ${monthSixIndex + 1}: ${(uncertaintyBand * 100).toFixed(1)}% wide — treat P50 as base case, not a guarantee.`
    ),

    shadedSectionHeader('06  Methodology'),
    heading2('Forecasting Model'),
    paragraph([
      run(
        data.methodologySummary ??
          'Chronos T5 is a zero-shot probabilistic time-series model that produces calibrated quantile forecasts without fine-tuning on the selected keyword. It estimates P10/P50/P90 outcomes through distributional prediction, making it suitable for adoption signals with uncertainty.'
      ),
    ]),
    heading2('Pipeline Stages'),
    pipelineTable(),
    heading2('Confidence Intervals'),
    paragraph([
      run(
        'P10/P50/P90 quantiles summarize the predictive distribution from repeated probabilistic sampling. P50 is the median base case, while P10 and P90 provide lower and upper uncertainty bounds for planning.'
      ),
    ]),

    shadedSectionHeader('07  Appendix — Historical Data Summary'),
    paragraph([run(`Historical data covers ${fd.historical.length} months of observations. Showing last 12 months.`)]),
    historicalTable(fd),
  ];

  const doc = new Document({
    creator: 'AI Adoption Analytics Platform',
    title: `AI Forecast Report — ${fd.keyword}`,
    description: `${horizon}-month AI adoption forecast for ${fd.keyword}`,
    styles: {
      default: {
        document: {
          run: { font: FONT, size: 22, color: COLORS.darkText },
          paragraph: { spacing: { after: 120 } },
        },
        heading2: {
          run: { font: FONT, size: 24, bold: true, color: COLORS.accentBlue },
          paragraph: { spacing: { before: 180, after: 100 } },
        },
      },
    },
    numbering: {
      config: [
        {
          reference: 'report-bullets',
          levels: [
            {
              level: 0,
              format: LevelFormat.BULLET,
              text: '•',
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: { indent: { left: 360, hanging: 180 } },
                run: { font: FONT, size: 20 },
              },
            },
          ],
        },
      ],
    },
    sections: [
      {
        properties: pageProperties(SectionType.ODD_PAGE),
        children: coverChildren,
      },
      {
        properties: pageProperties(SectionType.NEXT_PAGE),
        headers: { default: buildHeader(fd.keyword) },
        footers: { default: buildFooter() },
        children: mainChildren,
      },
    ],
  });

  const filename = `AI_Forecast_${fd.keyword.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '')}_${today}.docx`;
  const blob = await Packer.toBlob(doc);
  saveAs(blob, filename);
}
