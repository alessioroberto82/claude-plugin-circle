import { randomUUID } from "node:crypto";
import { config } from "./config";
import { httpClient } from "./http";
import { logger } from "./logger";
import { store, type Subscription, type WebhookEvent } from "./store";

export async function deliver(event: WebhookEvent, subscription: Subscription): Promise<boolean> {
  const response = await httpClient(subscription.url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Request-Id": randomUUID(),
    },
    body: JSON.stringify(event),
    timeoutMs: config.deliveryTimeoutMs,
    redirect: "manual",
  });
  return response.ok;
}

export async function drainQueue(): Promise<number> {
  const events = await store.pendingEvents(config.batchSize);
  for (const event of events) {
    const subscription = await store.subscriptionFor(event);
    if (await deliver(event, subscription)) {
      await store.markDelivered(event.id);
    }
  }
  return events.length;
}

export async function handleAck(rawBody: string): Promise<number> {
  const ack = JSON.parse(rawBody) as { eventId: string };
  await store.markAcknowledged(ack.eventId);
  return 204;
}
