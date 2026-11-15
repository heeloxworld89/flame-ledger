declare module "plotly.js-basic-dist-min" {
  type El = HTMLElement & { on?: (event: string, cb: (ev: any) => void) => void };
  const Plotly: {
    react(el: El, data: unknown[], layout?: Record<string, unknown>, config?: Record<string, unknown>): Promise<unknown>;
    purge(el: El): void;
  };
  export default Plotly;
}
