<?php

/**
 * Run the released plugin classes over the samples.
 *
 *     php run_checker.php /path/to/plugin-source
 */

use APP\plugins\generic\referenceCheck\classes\DoiExtractor;
use APP\plugins\generic\referenceCheck\classes\DoiLookup;
use APP\plugins\generic\referenceCheck\classes\HttpFetcher;
use APP\plugins\generic\referenceCheck\classes\ReferenceChecker;

$src = $argv[1] ?? exit("Usage: php run_checker.php /path/to/plugin-source\n");
require "{$src}/tests/bootstrap.php";
$dir = __DIR__;

$http = new class () implements HttpFetcher {
    public int $requests = 0;
    public array $codes = [];
    public function get(string $url): array
    {
        $this->requests++;
        $curl = curl_init($url);
        curl_setopt_array($curl, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_CONNECTTIMEOUT => 5,
            CURLOPT_TIMEOUT => 10,
            CURLOPT_FOLLOWLOCATION => true,
            CURLOPT_USERAGENT => 'OJSReferenceCheck/1.0',
            CURLOPT_HTTPHEADER => ['Accept: application/json'],
        ]);
        $body = curl_exec($curl);
        if ($body === false) {
            throw new RuntimeException(curl_error($curl));
        }
        $code = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
        $this->codes[$code] = ($this->codes[$code] ?? 0) + 1;
        return ['status' => $code, 'body' => $body];
    }
};

function readCsv(string $path): array
{
    $f = fopen($path, 'r');
    $head = fgetcsv($f, null, ',', '"', '');
    $rows = [];
    while (($row = fgetcsv($f, null, ',', '"', '')) !== false) {
        $rows[] = array_combine($head, $row);
    }
    return $rows;
}

$timingDois = [];
foreach (['a' => 'sample_a_retracted', 'b' => 'sample_b_other'] as $key => $name) {
    $rows = readCsv("{$dir}/{$name}.csv");
    // A long budget: these runs measure what is found, not speed
    $report = (new ReferenceChecker(new DoiLookup($http, 900)))
        ->check(array_map(fn ($r) => 'https://doi.org/' . $r['doi'], $rows));
    foreach ($rows as $i => &$row) {
        $row['status'] = $report['references'][$i]['status'];
        $row['dois'] = $report['references'][$i]['dois'];
        $timingDois[] = $row['doi'];
    }
    unset($row);
    file_put_contents("{$dir}/result_{$key}.json", json_encode(
        ['checkedAt' => $report['checkedAt'], 'rows' => $rows],
        JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE
    ));
    echo $key, ' ', json_encode(array_filter($report['summary'])), PHP_EOL;
}

$extractor = new DoiExtractor();
$misses = [];
$strings = readCsv("{$dir}/sample_c_strings.csv");
foreach ($strings as $r) {
    $found = $extractor->extract($r['reference']);
    if (!in_array(strtolower($r['deposited_doi']), array_map('strtolower', $found), true)) {
        $misses[] = $r + ['extracted' => $found];
    }
    $timingDois[] = $r['deposited_doi'];
}
file_put_contents("{$dir}/result_c.json", json_encode(
    ['n' => count($strings), 'misses' => $misses],
    JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE
));
echo 'c ', count($strings) - count($misses), '/', count($strings), PHP_EOL;

// Timing: 500 different DOIs, drawn evenly from the pooled list, 45 s budget
$unique = [];
foreach ($timingDois as $d) {
    $unique[strtolower($d)] ??= $d;
}
$unique = array_values($unique);
mt_srand(20261208);
shuffle($unique);
$list = array_map(fn ($d) => 'https://doi.org/' . $d, array_slice($unique, 0, 500));
$timing = [];
for ($run = 1; $run <= 3; $run++) {
    sleep(10);
    $start = microtime(true);
    $report = (new ReferenceChecker(new DoiLookup($http, 45)))->check($list);
    $timing[] = [
        'run' => $run,
        'references' => count($list),
        'seconds' => round(microtime(true) - $start, 1),
        'summary' => array_filter($report['summary']),
    ];
    echo json_encode(end($timing)), PHP_EOL;
}
file_put_contents("{$dir}/result_timing.json", json_encode(
    ['runs' => $timing, 'httpStatusCounts' => $http->codes, 'requests' => $http->requests, 'php' => PHP_VERSION],
    JSON_PRETTY_PRINT
));
