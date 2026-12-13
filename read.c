#include <stdio.h>
#include <stdlib.h>
#include <pdh.h>
#include <math.h>

// Reads the system thermal zone temperature in Celsius (returns -999 on error).
int check_temp(void);
int main(void)
{
    const char *status = "NORMAL";
    int temp, fan_pct;
    float tfan_pct;

    fan_pct = 0;
    temp = check_temp();

    if (temp == -999)
    {
        return 1;
    }

    tfan_pct = pow(((temp - 45.0) / 45.0), 2) * 100.0;

    // Clamp to 0..100% and prevent the squared curve from rising below 45°C.
    tfan_pct = (tfan_pct > 100) ? 100 : (temp < 45 || tfan_pct < 0) ? 0
                                                                    : tfan_pct;
    fan_pct = (int)round(tfan_pct);

    if (temp >= 95)
    {
        status = "CRITICAL";
    }
    else if (temp >= 75)
    {
        status = "WARNING";
    }

    // Output pure JSON to stdout so Layer 2 (Python) can parse it reliably.
    printf("{\"status\":\"%s\",\"temp\":%d,\"fan_pct\":%d}\n", status, temp, fan_pct);
    return 0;
}

int check_temp(void)
{
    PDH_HQUERY board = NULL;
    PDH_HCOUNTER gauge = NULL;

    PDH_STATUS rc = PdhOpenQueryA(NULL, 0, &board);
    if (rc != ERROR_SUCCESS)
    {
        fprintf(stderr, "Counter error: 0x%08lx\n", (unsigned long)rc);
        return -999;
    }

    // Measure required buffer size first before expanding the wildcard counter path.
    DWORD len = 0;
    PdhExpandWildCardPathA(NULL, "\\thermal zone information(*)\\temperature", NULL, &len, 0);
    if (len == 0)
    {
        fprintf(stderr, "No thermal sensor detected\n");
        PdhCloseQuery(board);
        return -999;
    }

    char *buf = malloc(len);
    if (buf == NULL)
    {
        fprintf(stderr, "No memory avalable\n");
        PdhCloseQuery(board);
        return -999;
    }

    rc = PdhExpandWildCardPathA(NULL,
                                "\\thermal zone information(*)\\temperature", buf, &len, 0);
    if (rc != ERROR_SUCCESS)
    {
        fprintf(stderr, "Counter error: 0x%08lx\n", (unsigned long)rc);
        PdhCloseQuery(board);
        free(buf);
        return -999;
    }

    rc = PdhAddEnglishCounterA(board, buf, 0, &gauge);
    if (rc != ERROR_SUCCESS)
    {
        fprintf(stderr, "Counter error: 0x%08lx\n", (unsigned long)rc);
        PdhCloseQuery(board);
        free(buf);
        return -999;
    }
    free(buf);

    PDH_FMT_COUNTERVALUE reading = {0};

    rc = PdhCollectQueryData(board);
    if (rc != ERROR_SUCCESS)
    {
        fprintf(stderr, "Counter error: 0x%08lx\n", (unsigned long)rc);
        PdhCloseQuery(board);
        return -999;
    }
    rc = PdhGetFormattedCounterValue(gauge, PDH_FMT_LONG, NULL, &reading);
    if (rc != ERROR_SUCCESS)
    {
        fprintf(stderr, "Counter error: 0x%08lx\n", (unsigned long)rc);
        PdhCloseQuery(board);
        return -999;
    }

    // Windows Thermal Zone Information reports temperature in Kelvin.
    int celsius = (int)reading.longValue - 273;
    PdhCloseQuery(board);
    return celsius;
}