[out:json][timeout:90][bbox:41.182,32.598,41.219,32.650];
(
 way[highway];
 way[leisure~"^(park|garden|playground)$"];
 way[landuse~"^(grass|recreation_ground|forest)$"];
 way[natural~"^(wood|water)$"];
 way[railway=rail];
 way[waterway];
 nwr[amenity~"^(townhall|hospital|bus_station|library|university|school|college|marketplace|theatre|community_centre)$"];
 nwr[place=square];
 nwr[railway=station];
 node[highway~"^(crossing|bus_stop)$"];
 node[barrier];
);
(._;>;);
out body qt;
