// The city builder reads downloads and pictures with Node. In the browser it is only used to shape a map, which needs none of that.
const no = () => { throw new Error("This part of the builder only runs in Node."); };
export const readExtract = no, overpass = no, sinkSea = (beyond) => beyond;
