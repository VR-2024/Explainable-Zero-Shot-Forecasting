/// <reference types="vite/client" />

declare module 'react-plotly.js' {
  import { Component } from 'react';
  import { PlotData, Layout, Config } from 'plotly.js';

  interface PlotParams {
    data: Partial<PlotData>[];
    layout: Partial<Layout>;
    config?: Partial<Config>;
    style?: React.CSSProperties;
    useResizeHandler?: boolean;
    className?: string;
    onInitialized?: (figure: Readonly<any>, graphDiv: Readonly<HTMLElement>) => void;
    onUpdate?: (figure: Readonly<any>, graphDiv: Readonly<HTMLElement>) => void;
    onPurge?: (figure: Readonly<any>, graphDiv: Readonly<HTMLElement>) => void;
    onError?: (err: Readonly<Error>) => void;
  }

  export default class Plot extends Component<PlotParams> {}
}

declare module 'react-plotly.js/factory' {
  export default function createPlotlyComponent(plotly: any): any;
}

declare module 'plotly.js-dist-min' {
  import * as Plotly from 'plotly.js';
  export = Plotly;
}